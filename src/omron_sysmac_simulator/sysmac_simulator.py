# Sysmac Simulator Connection
# Copyright (C) 2024 Joseph Ryan
# Copyright (C) 2021 Simumatik AB
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.

import ctypes
import re
import struct
import unicodedata


class SimulatorVariable:
    def __init__(self, revision: str, address: str, size: int):
        self.revision = revision
        self.address = address
        self.size = size
        self.type = None
        self.low_index = None
        self.high_index = None


class SysmacSimulator:

    def __init__(self):
        self.ip_address = '127.0.0.1'
        self.port = 7000
        self.nex_socket_dll = None
        self.handle = ctypes.c_short()
        self.variable_dictionary = {}

    def _describe_non_ascii(self, text):
        for index, char in enumerate(str(text)):
            if ord(char) > 127:
                name = unicodedata.name(char, "unknown character")
                return f"{char!r} at position {index + 1} ({name}, U+{ord(char):04X})"
        return None

    def _validate_ascii(self, text, label):
        issue = self._describe_non_ascii(text)
        if issue:
            raise ValueError(
                f"{label} contains a character outside ASCII: {issue}. "
                "The Omron Sysmac simulator command interface used by Sysmac I/O Link only accepts ASCII. "
                "Replace characters such as ç/ã/é in variable names or strings before starting the simulation."
            )

    # Number of bytes that must be transferred for each Sysmac data type.
    # The previous implementation hard-coded 2 bytes for every read/write,
    # which silently corrupted any type that is not 2 bytes wide (BOOL,
    # SINT/USINT, DINT/UDINT/REAL, LINT/ULINT/LREAL and STRING). That is the
    # reason sensors/actuators of those types appeared "connected" but never
    # exchanged a correct value.
    _FIXED_TYPE_BYTES = {
        'BOOL': 1,
        'SINT': 1,
        'USINT': 1,
        'BYTE': 1,
        'INT': 2,
        'UINT': 2,
        'WORD': 2,
        'DINT': 4,
        'UDINT': 4,
        'DWORD': 4,
        'REAL': 4,
        'LINT': 8,
        'ULINT': 8,
        'LWORD': 8,
        'LREAL': 8,
    }

    def _byte_length_for_type(self, data_type, size):
        """Return the byte count to transfer for a Sysmac variable.

        For scalar types the width is fixed by the type. For STRING (and any
        unknown type) we fall back to the byte size derived from the variable
        address reported by the simulator.
        """
        if not data_type:
            raise ValueError(
                'Cannot determine transfer length because the variable data type is unknown. '
                'Re-import the Sysmac globals file with datatype information.'
            )
        key = data_type.upper()
        fixed = self._FIXED_TYPE_BYTES.get(key)
        if fixed is not None:
            return fixed
        # STRING[n] and arrays/structures: use the size reported by the address.
        if size and size > 0:
            return int(size)
        raise ValueError(
            f'Cannot determine the byte length for Sysmac type {data_type!r}. '
            'The simulator did not report a usable size for this variable.'
        )

    NEX_SOCKET_DLL_PATH = 'C:\\Program Files\\OMRON\\Sysmac Studio\\MATLAB\\Win64\\NexSocket.dll'

    def connect(self):
        import os
        if not os.path.exists(self.NEX_SOCKET_DLL_PATH):
            raise FileNotFoundError(
                'Could not find the Sysmac simulator interface NexSocket.dll at '
                f'"{self.NEX_SOCKET_DLL_PATH}". Install Sysmac Studio (it ships this DLL) '
                'or correct the path before starting the simulation.'
            )
        try:
            self.nex_socket_dll = ctypes.WinDLL(self.NEX_SOCKET_DLL_PATH)
        except OSError as exc:
            raise RuntimeError(
                f'Failed to load NexSocket.dll ("{self.NEX_SOCKET_DLL_PATH}"). '
                'Make sure the Sysmac Studio installation and its Visual C++ runtime are intact. '
                f'Underlying error: {exc}'
            ) from exc

        # NexSocket returns negative status codes on failure; the original code
        # ignored them, so a failed connection only blew up later with a
        # confusing error. Declare return types and check them explicitly.
        self.nex_socket_dll.NexSock_initialize.restype = ctypes.c_int
        self.nex_socket_dll.NexSockClient_connect.restype = ctypes.c_int

        init_status = self.nex_socket_dll.NexSock_initialize()
        if init_status is not None and init_status < 0:
            raise RuntimeError(
                f'NexSock_initialize failed (status {init_status}). '
                'The Sysmac simulator interface could not be initialized.'
            )

        connect_status = self.nex_socket_dll.NexSockClient_connect(
            ctypes.byref(self.handle),
            self.ip_address.encode('ascii'),
            ctypes.c_int16(self.port),
        )
        if connect_status is not None and connect_status < 0:
            raise ConnectionError(
                f'Could not connect to the Sysmac PLC simulator at {self.ip_address}:{self.port} '
                f'(status {connect_status}). Start the Sysmac Studio simulation (PLC Simulator) and '
                'make sure it is running before launching Sysmac I/O Link.'
            )

    def disconnect(self):
        if self.nex_socket_dll is None:
            return
        try:
            self.nex_socket_dll.NexSock_close(self.handle.value)
        finally:
            self.nex_socket_dll.NexSock_terminate()

    def get_variable_info(self, variable_name: str):
        self._validate_ascii(variable_name, f'Variable name "{variable_name}"')
        not_found_help = (
            f'The Sysmac simulator does not recognize variable "{variable_name}". '
            'Most common cause: the Sysmac project currently running in the PLC simulator '
            'is NOT the project these mappings/globals belong to, or the variable is not '
            'published (set Network Publish = Publish Only / Input / Output for it). '
            'Open and run the matching Sysmac project, re-export its globals, then start again.'
        )
        try:
            response, error = self.send_command(f'GetVarAddrText 1 VAR://{variable_name}')
        except RuntimeError as exc:
            # An empty/negative NexSocket reply here almost always means the
            # variable is unknown to the running project. Give actionable text.
            raise ValueError(not_found_help) from exc
        # The original code indexed response[0]/response[2] blindly. When the
        # variable does not exist or is not published, the simulator returns a
        # shorter response and this raised an opaque IndexError.
        if not response or len(response) < 3:
            raise ValueError(not_found_help)
        try:
            revision = response[0].decode('ascii')
            address = response[2].decode('ascii')[:-1]
            size = int(address.split(',')[-1]) // 8
        except (UnicodeDecodeError, ValueError, IndexError) as exc:
            raise ValueError(
                f'Could not parse the Sysmac address for variable "{variable_name}" '
                f'(simulator response: {response!r}). {exc}'
            ) from exc
        variable_info = SimulatorVariable(revision, address, size)
        return variable_info

    def _parse_globals_row(self, line: str):
        raw_line = line.rstrip('\r\n')
        if not raw_line.strip():
            return None
        if 'do not publish' in raw_line.lower():
            return None

        if '\t' in raw_line:
            columns = [column.strip() for column in raw_line.split('\t')]
            if len(columns) >= 3:
                header = [column.upper() for column in columns[:3]]
                if header == ['HOST', 'NAME', 'DATATYPE']:
                    return None
                if columns[1] and columns[2]:
                    return columns[1], columns[2]

        tokens = raw_line.split()
        if len(tokens) < 2:
            return None
        first = tokens[0].upper()
        second = tokens[1].upper()
        if first in {'HOST', 'NAME', 'DATATYPE'}:
            return None
        if first in {'RW', 'IN', 'OUT'}:
            return None
        if first == 'HOST' or second == 'NAME':
            return None

        return tokens[0], tokens[1]

    def populate_from_file(self, filename: str, allowed_names=None):
        """Resolve simulator addresses for the project's global variables.

        Each variable resolved here costs one round-trip to the simulator
        (``get_variable_info``). On large projects, resolving *every* exported
        global made startup very slow and pegged the CPU. When ``allowed_names``
        is provided (the set of variable names actually used by the mappings),
        only those variables are resolved, which keeps startup fast and scales
        with the mapping count instead of the whole global table.
        """
        if allowed_names is not None:
            allowed_names = set(allowed_names)

        with open(filename, 'r', encoding='utf-8-sig') as file:
            for line in file:
                parsed = self._parse_globals_row(line)
                if parsed is None:
                    continue

                variable_name, raw_data_type = parsed
                if re.search(r'\[.*?\]', raw_data_type):
                    indexes = re.findall(r'\[.*?\]', raw_data_type)
                    data_type = re.sub(r'\[.*?\]', '', raw_data_type)
                    if len(indexes) > 0:
                        indexes = re.sub(r'[\[{}\]]', '', indexes[0]).split('..')
                    index = int(indexes[0])
                    end = int(indexes[1])
                    while index <= end:
                        indexed_name = variable_name + f'[{index}]'
                        index = index + 1
                        if allowed_names is not None and indexed_name not in allowed_names:
                            continue
                        sim_variable = self.get_variable_info(indexed_name)
                        sim_variable.type = data_type
                        self.variable_dictionary[indexed_name] = sim_variable
                else:
                    if allowed_names is not None and variable_name not in allowed_names:
                        continue
                    sim_variable = self.get_variable_info(variable_name)
                    sim_variable.type = raw_data_type
                    self.variable_dictionary[variable_name] = sim_variable

    def read_variable(self, variable_name: str):
        if variable_name not in self.variable_dictionary:
            self.variable_dictionary[variable_name] = self.get_variable_info(variable_name)
        variable_info = self.variable_dictionary[variable_name]
        if variable_info.type is None:
            raise ValueError(f'Variable type is unknown for "{variable_name}". Re-import the Sysmac globals file.')
        byte_length = self._byte_length_for_type(variable_info.type, variable_info.size)
        command = f'AsyncReadMemText {variable_info.revision} 1 {variable_info.address},{byte_length}'
        chunks = self.send_command(command)[0]
        if not chunks or not chunks[0]:
            raise RuntimeError(
                f'The Sysmac simulator returned no data when reading "{variable_name}" '
                f'({variable_info.type}). Confirm the simulation is running and the variable is published.'
            )
        response = self._unpack_bytes(chunks[0], variable_info.type)
        return response

    def write_variable(self, variable_name: str, value):
        if variable_name not in self.variable_dictionary:
            self.variable_dictionary[variable_name] = self.get_variable_info(variable_name)
        variable_info = self.variable_dictionary[variable_name]
        if variable_info.type is None:
            raise ValueError(f'Variable type is unknown for "{variable_name}". Re-import the Sysmac globals file.')
        if value is None:
            raise ValueError(
                f'Cannot write None to "{variable_name}" ({variable_info.type}). '
                'Check the Factory I/O mapping/backend/address for this variable.'
            )
        byte_length = self._byte_length_for_type(variable_info.type, variable_info.size)
        send_bytes = self._pack_bytes(value, variable_info.type, byte_length)
        command = (
            f'AsyncWriteMemText {variable_info.revision} 1 {variable_info.address},{byte_length},'
            + send_bytes.hex()
        )
        try:
            response = self.send_command(command)
        except RuntimeError as exc:
            msg = str(exc)
            # ERROR=0105 / Invalid parameter on a write almost always means the
            # target variable is not network-writable in the running project.
            if '0105' in msg or 'invalid parameter' in msg.lower():
                raise RuntimeError(
                    f'The Sysmac simulator refused to write "{variable_name}" '
                    f'({variable_info.type}). The variable is most likely NOT '
                    'network-writable: it is tied to a hardware I/O input, is '
                    'read-only, or is an array/structure member. For a value the '
                    'bridge must push (e.g. a scale reading), declare a plain '
                    'published global of this type (BOOL/INT/REAL) that is NOT '
                    'assigned to an I/O input, and map to that one. '
                    f'(simulator said: {msg})'
                ) from exc
            raise
        return response

    def _unpack_bytes(self, data, data_type):
        if not data_type:
            raise ValueError('Cannot unpack Sysmac value because the variable data type is unknown.')
        data_type = data_type.upper()
        result = None
        if data_type == 'BOOL':
            if data == b'\x01':
                result = True
            else:
                result = False
        elif data_type == 'SINT':
            result = struct.unpack("<b", data)[0]
        elif data_type == 'INT':
            result = struct.unpack("<h", data)[0]
        elif data_type == 'DINT':
            result = struct.unpack("<l", data)[0]
        elif data_type == 'LINT':
            result = struct.unpack("<q", data)[0]
        elif data_type == 'USINT':
            result = struct.unpack("<B", data)[0]
        elif data_type == 'UINT':
            result = struct.unpack("<H", data)[0]
        elif data_type == 'UDINT':
            result = struct.unpack("<L", data)[0]
        elif data_type == 'ULINT':
            result = struct.unpack("<Q", data)[0]
        elif data_type == 'REAL':
            result = struct.unpack("<f", data)[0]
        elif data_type == 'LREAL':
            result = struct.unpack("<d", data)[0]
        elif 'STRING' in data_type:
            result = data.decode('ascii').strip('\x00')
        else:
            raise ValueError(f'Unsupported Sysmac data type: {data_type}')
        return result

    def _pack_bytes(self, data, data_type, size):
        if not data_type:
            raise ValueError('Cannot pack Sysmac value because the variable data type is unknown.')
        data_type = data_type.upper()
        packed_bytes = b''
        if data_type == 'BOOL':
            if data:
                packed_bytes = b'\x01'
            else:
                packed_bytes = b'\x00'
        elif data_type == 'SINT':
            packed_bytes = struct.pack("<b", data)
        elif data_type == 'INT':
            packed_bytes = struct.pack("<h", data)
        elif data_type == 'DINT':
            packed_bytes = struct.pack("<l", data)
        elif data_type == 'LINT':
            packed_bytes = struct.pack("<q", data)
        elif data_type == 'USINT':
            packed_bytes = struct.pack("<B", data)
        elif data_type == 'UINT':
            packed_bytes = struct.pack("<H", data)
        elif data_type == 'UDINT':
            packed_bytes = struct.pack("<L", data)
        elif data_type == 'ULINT':
            packed_bytes = struct.pack("<Q", data)
        elif data_type == 'REAL':
            packed_bytes = struct.pack("<f", data)
        elif data_type == 'LREAL':
            packed_bytes = struct.pack("<d", data)
        elif 'STRING' in data_type:
            if data is None:
                data = ''
            data = str(data)
            self._validate_ascii(data, f'String value for Sysmac type {data_type}')
            packed_bytes = data.encode('ascii')
            if len(packed_bytes) > size:
                raise ValueError(
                    f'String value {data!r} is too long for {data_type}: '
                    f'{len(packed_bytes)} bytes, maximum {size}.'
                )
            length_difference = size - len(packed_bytes)
            packed_bytes += length_difference * b'\x00'
        else:
            raise ValueError(f'Unsupported Sysmac data type: {data_type}')
        return packed_bytes

    def send_command(self, command):
        response = []
        error = None
        buffer = ctypes.create_string_buffer(512)
        self._validate_ascii(command, 'Sysmac simulator command')
        command_bytes = command.encode('ascii')
        # NexSock_send returns an implementation-defined status that may be
        # negative without indicating a fatal error (the original driver ignored
        # it and relied on the receive side for errors). Treating it as fatal
        # caused valid variables (e.g. B2) to be wrongly rejected, so we keep the
        # original behaviour: send, then let the receive loop surface real errors.
        self.nex_socket_dll.NexSock_send(self.handle, command_bytes, len(command_bytes))
        chunks = 0
        while True:
            response_length = self.nex_socket_dll.NexSock_receive(self.handle, buffer, 512)
            if response_length == 0:
                break
            elif response_length < 0:
                error = buffer.value.decode('ascii', errors='replace')
                raise RuntimeError(f'Sysmac simulator returned an error for command "{command}": {error}')
            else:
                response.append(buffer[:response_length])
            chunks += 1
            if chunks > 1024:
                raise RuntimeError(f'Sysmac simulator response did not finish for command "{command}".')
        return response, error
