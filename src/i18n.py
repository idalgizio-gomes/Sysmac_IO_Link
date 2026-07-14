"""Translations for the Sysmac I/O Link configurator.

Each language maps the same set of string keys. ``tr(lang, key)`` falls back to
English and then to the key itself, so a missing translation never crashes the
UI. Add a language by adding one dict; the selector picks it up automatically.
"""

LANGUAGES = {
    "en": "English",
    "pt": "Português",
    "es": "Español",
    "fr": "Français",
    "de": "Deutsch",
    "it": "Italiano",
    "nl": "Nederlands",
    "pl": "Polski",
    "gl": "Galego",
    "ca": "Català",
    "zh": "中文",
}

# English is the reference set: every key used by the UI must exist here.
_EN = {
    "app_title": "Sysmac I/O Link",
    "menu_file": "Project",
    "data_folder": "Data folder",
    "choose_folder": "Choose folder…",
    "save": "Save",
    "saved": "Saved.",
    "reload": "Reload",
    "import_globals": "Import globals…",
    "import_csv": "Import CSV…",
    "mappings": "Mappings",
    "add": "Add",
    "update": "Update",
    "delete": "Delete",
    "duplicate": "Duplicate",
    "direction": "Direction",
    "group": "Factory I/O group",
    "type": "Type",
    "address": "Address",
    "sysmac_name": "Sysmac variable",
    "to_sysmac": "Factory → Sysmac (sensor)",
    "from_sysmac": "Sysmac → Factory (actuator)",
    "settings": "Settings",
    "backend": "Communication mode",
    "poll_ms": "Poll interval (ms)",
    "globals_file": "Globals file",
    "modbus_host": "Modbus host",
    "modbus_port": "Modbus port",
    "modbus_unit": "Modbus unit ID",
    "modbus_timeout": "Modbus timeout (s)",
    "appearance": "Appearance",
    "light": "Light",
    "dark": "Dark",
    "system": "System",
    "language": "Language",
    "test_sysmac": "Test Sysmac",
    "test_factory": "Test Factory I/O",
    "start_bridge": "Start simulation",
    "stop_bridge": "Stop simulation",
    "bridge_running": "Simulation running.",
    "bridge_stopped": "Simulation stopped.",
    "log": "Log",
    "row": "Row",
    "ok": "OK",
    "error": "Error",
    "warning": "Warning",
    "info": "Information",
    "no_folder": "Choose a data folder first.",
    "name_required": "The Sysmac variable name is required.",
    "ascii_only": "Use only ASCII characters (no ç, ã, é…) in the Sysmac name.",
    "addr_int": "Address must be a whole number ≥ 0.",
    "select_row": "Select a row in the table first.",
    "driver_hint_sdk": "Factory I/O driver must be set to 'None' (native SDK memory map).",
    "driver_hint_modbus": "Factory I/O driver must be set to 'Modbus TCP/IP Server'.",
    "count_mappings": "{n} mappings",
    "confirm_delete": "Delete the selected mapping?",
    "yes": "Yes",
    "no": "No",
    "ready": "Ready.",
    "loaded_folder": "Loaded {n} mappings from {path}",
    "globals_set": "Globals file set: {path}",
    "csv_imported": "Imported {n} mappings from CSV.",
    "test_sysmac_ok": "Sysmac simulator reachable.",
    "test_sysmac_fail": "Sysmac simulator not reachable: {err}",
    "test_factory_ok": "Factory I/O reachable ({mode}).",
    "test_factory_fail": "Factory I/O not reachable: {err}",
    "comm_help": "Communication modes",
    "driver_not_bridged": ("this Factory I/O driver talks to a different controller and is not "
                           "carried by the Sysmac bridge. For Omron Sysmac use 'None (SDK)' or "
                           "'Modbus TCP/IP Server'."),
    "export_csv": "Export CSV…",
    "paste_globals": "Paste globals…",
    "paste_globals_title": "Paste exported global variables",
    "paste_globals_hint": "Paste the text exported from Sysmac Studio (Host / Name / Datatype, tab-separated). It will be saved as the globals file in the data folder.",
    "zoom_in": "Zoom +",
    "zoom_out": "Zoom −",
    "zoom_reset": "Reset zoom",
    "menu_about": "About",
    "menu_help": "Help",
    "creators": "Creators",
    "close": "Close",
    "open_github": "Open GitHub",
    "exported_csv": "Exported {n} mappings to {path}",
    "bridge_error_title": "Simulation error",
    "bridge_warn_title": "Warning",
    "help_title": "Help — how to use",
    "about_title": "About Sysmac I/O Link",
    "import_replace_confirm": "Importing replaces the current {n} mapping(s). Continue?",
    "confirm_delete_n": "Delete {n} selected mapping(s)?",
    "err_not_recognized": ("The Sysmac simulator does not recognize this variable. The project "
                           "running in the PLC simulator is probably not the one these mappings "
                           "belong to, or the variable is not published (Network Publish). Run the "
                           "matching project and re-export its globals."),
    "err_not_writable": ("The Sysmac simulator refused to write this variable. It is most likely "
                         "not network-writable (tied to an I/O input, read-only, or an array "
                         "member). Use a published global of the right type (BOOL/INT/REAL)."),
    "err_no_data": ("The Sysmac simulator returned no data for this variable. Confirm the "
                    "simulation is running and the variable is published."),
    "help_body": (
        "WHAT THIS APP DOES\n"
        "Bridges Factory I/O and the Omron Sysmac PLC simulator: it reads Factory I/O\n"
        "and writes the values into Sysmac variables (sensors), and reads Sysmac and\n"
        "writes to Factory I/O (actuators), every poll cycle.\n\n"
        "QUICK START\n"
        "1) 'Choose folder' — pick the data folder with factoryio_sysmac_map.json.\n"
        "2) 'Import globals' or 'Paste globals' — load the Sysmac variables\n"
        "   (Host / Name / Datatype, as exported by Sysmac Studio).\n"
        "3) Add mappings (see editor on the right). Direction auto-sets from the group.\n"
        "4) Choose the communication mode and set the matching driver in Factory I/O.\n"
        "5) Run the PLC simulation in Sysmac Studio; press 'Start simulation'.\n\n"
        "BUTTONS\n"
        "• Choose folder — selects the data folder (config + globals); remembered.\n"
        "• Save — writes factoryio_sysmac_map.json to the data folder.\n"
        "• Reload — reloads the config from disk (discards unsaved edits).\n"
        "• Import CSV — REPLACES the mappings from a CSV (columns: direction, group,\n"
        "  type, address, sysmac). Export CSV — saves the current mappings to CSV.\n"
        "• Import globals — pick the exported globals file. Paste globals — paste the\n"
        "  exported text into a window; it is saved as the globals file.\n"
        "• Test Sysmac — really connects to the PLC simulator (NexSocket).\n"
        "• Test Factory I/O — really probes Factory I/O (SDK memory map, or Modbus).\n"
        "• Start / Stop simulation — runs/stops the bridge (live log below).\n"
        "• A+ / A− (or Ctrl+wheel, Ctrl +/−/0) — zoom the table font.\n"
        "• Language / Appearance — UI language and Light/Dark/System theme.\n\n"
        "MAPPINGS TABLE\n"
        "• Each row = one Factory I/O point ↔ one Sysmac variable.\n"
        "• Search box filters rows; duplicate Factory addresses are highlighted.\n"
        "• Select one row to edit it; select several (Ctrl/Shift) and press Delete\n"
        "  to remove them all at once.\n"
        "• Direction: input → 'Factory→Sysmac' (sensor); output → 'Sysmac→Factory'\n"
        "  (actuator). Type must match the Sysmac variable (BOOL/INT/REAL/…).\n\n"
        "SETTINGS\n"
        "• Communication mode — how the bridge reaches Factory I/O (see below).\n"
        "• Poll interval (ms) — bridge cycle time (min 20 ms; 100 ms default).\n"
        "• Globals file — path to the exported Sysmac globals.\n"
        "• Modbus host / port — used only in Modbus mode (default 127.0.0.1:502).\n\n"
        "COMMUNICATION MODES (and how to set Factory I/O correctly)\n"
        "• None (Factory I/O SDK) — DEFAULT. In Factory I/O set the I/O driver to\n"
        "  'None'. The bridge talks to Factory I/O directly via the SDK memory map.\n"
        "  No Modbus needed. Best for Omron Sysmac.\n"
        "• Modbus TCP/IP Server — in Factory I/O set the driver to 'Modbus TCP/IP\n"
        "  Server'; the bridge connects as a Modbus client (host/port above).\n"
        "• Other Factory I/O drivers (Allen-Bradley, Siemens, OPC, …) are listed for\n"
        "  completeness but are NOT carried by this bridge (they talk to other PLCs).\n\n"
        "COMMON ERRORS\n"
        "• 'does not recognize variable' — the running Sysmac project is not the one\n"
        "  these mappings belong to, or the variable is not published (set Network\n"
        "  Publish). Run the matching project and re-export globals.\n"
        "• 'character outside ASCII' (e.g. ç) — rename the Sysmac variable/string.\n"
        "• 'Invalid parameter' when writing a value — the target Sysmac variable is\n"
        "  not network-writable (e.g. it is tied to an I/O input). Make it a plain\n"
        "  published global of the right type (BOOL/INT/REAL) and write to that.\n\n"
        "Tip: zoom the table with Ctrl + mouse wheel, or the A+/A− buttons."
    ),
    "about_body": (
        "Sysmac I/O Link — bridge between Factory I/O and the Omron Sysmac Studio "
        "PLC simulator (Sysmac I/O Link), with the configurator GUI.\n\n"
        "Optimised build: faster open on large projects, lower CPU during "
        "simulation, clearer errors, and corrected sensor/actuator communication.\n\n"
        "Credits:"
    ),
}

# Only keys that differ from English need to be supplied per language; missing
# ones fall back to English.
_PT = {
    "menu_file": "Projeto",
    "data_folder": "Pasta de dados",
    "choose_folder": "Escolher pasta…",
    "save": "Guardar",
    "saved": "Guardado.",
    "reload": "Recarregar",
    "import_globals": "Importar globais…",
    "import_csv": "Importar CSV…",
    "mappings": "Mapeamentos",
    "add": "Adicionar",
    "update": "Atualizar",
    "delete": "Eliminar",
    "duplicate": "Duplicar",
    "direction": "Direção",
    "group": "Grupo Factory I/O",
    "type": "Tipo",
    "address": "Endereço",
    "sysmac_name": "Variável Sysmac",
    "to_sysmac": "Factory → Sysmac (sensor)",
    "from_sysmac": "Sysmac → Factory (atuador)",
    "settings": "Definições",
    "backend": "Modo de comunicação",
    "poll_ms": "Intervalo de polling (ms)",
    "globals_file": "Ficheiro de globais",
    "modbus_host": "Host Modbus",
    "modbus_port": "Porta Modbus",
    "modbus_unit": "Unit ID Modbus",
    "modbus_timeout": "Timeout Modbus (s)",
    "appearance": "Aparência",
    "light": "Claro",
    "dark": "Escuro",
    "system": "Sistema",
    "language": "Idioma",
    "test_sysmac": "Testar Sysmac",
    "test_factory": "Testar Factory I/O",
    "start_bridge": "Iniciar simulação",
    "stop_bridge": "Parar simulação",
    "bridge_running": "Simulação a correr.",
    "bridge_stopped": "Simulação parada.",
    "log": "Registo",
    "row": "Linha",
    "no_folder": "Escolhe primeiro uma pasta de dados.",
    "name_required": "O nome da variável Sysmac é obrigatório.",
    "ascii_only": "Usa apenas caracteres ASCII (sem ç, ã, é…) no nome Sysmac.",
    "addr_int": "O endereço tem de ser um inteiro ≥ 0.",
    "select_row": "Seleciona primeiro uma linha na tabela.",
    "driver_hint_sdk": "O driver do Factory I/O deve estar em 'None' (SDK nativo).",
    "driver_hint_modbus": "O driver do Factory I/O deve estar em 'Modbus TCP/IP Server'.",
    "count_mappings": "{n} mapeamentos",
    "confirm_delete": "Eliminar o mapeamento selecionado?",
    "yes": "Sim",
    "no": "Não",
    "ready": "Pronto.",
    "loaded_folder": "Carregados {n} mapeamentos de {path}",
    "globals_set": "Ficheiro de globais definido: {path}",
    "csv_imported": "Importados {n} mapeamentos do CSV.",
    "test_sysmac_ok": "Simulador Sysmac acessível.",
    "test_sysmac_fail": "Simulador Sysmac inacessível: {err}",
    "test_factory_ok": "Factory I/O acessível ({mode}).",
    "test_factory_fail": "Factory I/O inacessível: {err}",
    "comm_help": "Modos de comunicação",
    "driver_not_bridged": ("este driver do Factory I/O comunica com outro controlador e não é "
                           "transportado pelo bridge Sysmac. Para o Omron Sysmac usa 'None (SDK)' "
                           "ou 'Modbus TCP/IP Server'."),
    "error": "Erro",
    "warning": "Aviso",
    "info": "Informação",
    "ready": "Pronto.",
    "export_csv": "Exportar CSV…",
    "paste_globals": "Colar globais…",
    "paste_globals_title": "Colar variáveis globais exportadas",
    "paste_globals_hint": "Cola aqui o texto exportado do Sysmac Studio (Host / Name / Datatype, separado por tabulações). Será guardado como o ficheiro de globais na pasta de dados.",
    "zoom_in": "Zoom +",
    "zoom_out": "Zoom −",
    "zoom_reset": "Repor zoom",
    "menu_about": "Sobre",
    "menu_help": "Ajuda",
    "creators": "Criadores",
    "close": "Fechar",
    "open_github": "Abrir GitHub",
    "exported_csv": "Exportados {n} mapeamentos para {path}",
    "bridge_error_title": "Erro de simulação",
    "bridge_warn_title": "Aviso",
    "help_title": "Ajuda — como usar",
    "about_title": "Sobre o Sysmac I/O Link",
    "import_replace_confirm": "Importar substitui os {n} mapeamento(s) atuais. Continuar?",
    "confirm_delete_n": "Eliminar {n} mapeamento(s) selecionado(s)?",
    "err_not_recognized": ("O simulador Sysmac não reconhece esta variável. O projeto que está a "
                           "correr no simulador de PLC provavelmente não é o destes mapeamentos, ou "
                           "a variável não está publicada (Network Publish). Corre o projeto certo e "
                           "reexporta as globais."),
    "err_not_writable": ("O simulador Sysmac recusou escrever esta variável. Muito provavelmente não "
                         "é escrevível pela rede (amarrada a uma entrada de I/O, só-leitura, ou "
                         "membro de array). Usa uma global publicada do tipo certo (BOOL/INT/REAL)."),
    "err_no_data": ("O simulador Sysmac não devolveu dados para esta variável. Confirma que a "
                    "simulação está a correr e que a variável está publicada."),
    "help_body": (
        "O QUE FAZ ESTA APP\n"
        "Faz a ponte entre o Factory I/O e o simulador de PLC do Omron Sysmac: lê o\n"
        "Factory I/O e escreve os valores em variáveis Sysmac (sensores), e lê o Sysmac\n"
        "e escreve no Factory I/O (atuadores), a cada ciclo de polling.\n\n"
        "INÍCIO RÁPIDO\n"
        "1) 'Escolher pasta' — a pasta de dados com o factoryio_sysmac_map.json.\n"
        "2) 'Importar globais' ou 'Colar globais' — carrega as variáveis Sysmac\n"
        "   (Host / Name / Datatype, como exportadas pelo Sysmac Studio).\n"
        "3) Adiciona mapeamentos (editor à direita). A direção define-se pelo grupo.\n"
        "4) Escolhe o modo de comunicação e põe o driver certo no Factory I/O.\n"
        "5) Corre a simulação do PLC no Sysmac Studio; carrega em 'Iniciar simulação'.\n\n"
        "BOTÕES\n"
        "• Escolher pasta — escolhe a pasta de dados (config + globais); é lembrada.\n"
        "• Guardar — grava o factoryio_sysmac_map.json na pasta de dados.\n"
        "• Recarregar — recarrega a config do disco (descarta alterações não guardadas).\n"
        "• Importar CSV — SUBSTITUI os mapeamentos a partir de um CSV (colunas: direction,\n"
        "  group, type, address, sysmac). Exportar CSV — grava os mapeamentos atuais.\n"
        "• Importar globais — escolhe o ficheiro de globais. Colar globais — cola o texto\n"
        "  exportado numa janela; é guardado como ficheiro de globais.\n"
        "• Testar Sysmac — liga mesmo ao simulador de PLC (NexSocket).\n"
        "• Testar Factory I/O — testa mesmo o Factory I/O (memory map SDK, ou Modbus).\n"
        "• Iniciar / Parar simulação — corre/para o bridge (registo ao vivo em baixo).\n"
        "• A+ / A− (ou Ctrl+roda, Ctrl +/−/0) — zoom à fonte da tabela.\n"
        "• Idioma / Aparência — língua da interface e tema Claro/Escuro/Sistema.\n\n"
        "TABELA DE MAPEAMENTOS\n"
        "• Cada linha = um ponto de I/O do Factory ↔ uma variável Sysmac.\n"
        "• A caixa de pesquisa filtra; endereços Factory duplicados ficam destacados.\n"
        "• Seleciona uma linha para editar; seleciona várias (Ctrl/Shift) e carrega em\n"
        "  Eliminar para apagar todas de uma vez.\n"
        "• Direção: input → 'Factory→Sysmac' (sensor); output → 'Sysmac→Factory'\n"
        "  (atuador). O tipo tem de bater com a variável Sysmac (BOOL/INT/REAL/…).\n\n"
        "DEFINIÇÕES\n"
        "• Modo de comunicação — como o bridge chega ao Factory I/O (ver abaixo).\n"
        "• Intervalo de polling (ms) — tempo de ciclo (mín. 20 ms; 100 ms por defeito).\n"
        "• Ficheiro de globais — caminho das globais Sysmac exportadas.\n"
        "• Host / porta Modbus — só no modo Modbus (por defeito 127.0.0.1:502).\n\n"
        "MODOS DE COMUNICAÇÃO (e como configurar o Factory I/O corretamente)\n"
        "• None (Factory I/O SDK) — PREDEFINIDO. No Factory I/O põe o driver em 'None'.\n"
        "  O bridge fala diretamente com o Factory I/O pela memory map do SDK. Sem\n"
        "  Modbus. É o ideal para o Omron Sysmac.\n"
        "• Modbus TCP/IP Server — no Factory I/O põe o driver em 'Modbus TCP/IP Server';\n"
        "  o bridge liga-se como cliente Modbus (host/porta acima).\n"
        "• Outros drivers do Factory I/O (Allen-Bradley, Siemens, OPC, …) aparecem por\n"
        "  completude, mas NÃO são transportados por este bridge (são para outros PLCs).\n\n"
        "ERROS COMUNS\n"
        "• 'não reconhece a variável' — o projeto Sysmac a correr não é o destes\n"
        "  mapeamentos, ou a variável não está publicada (Network Publish). Corre o\n"
        "  projeto certo e reexporta as globais.\n"
        "• 'caráter fora de ASCII' (ex.: ç) — renomeia a variável/string Sysmac.\n"
        "• 'Invalid parameter' ao escrever um valor — a variável Sysmac de destino não é\n"
        "  escrevível pela rede (ex.: está amarrada a uma entrada de I/O). Cria uma\n"
        "  global publicada normal do tipo certo (BOOL/INT/REAL) e escreve nessa.\n\n"
        "Dica: faz zoom à tabela com Ctrl + roda do rato, ou os botões A+/A−."
    ),
    "about_body": (
        "Sysmac I/O Link — ponte entre o Factory I/O e o simulador de PLC do Omron "
        "Sysmac Studio (Sysmac I/O Link), com a interface de configuração.\n\n"
        "Versão otimizada: abertura mais rápida em projetos grandes, menos CPU "
        "durante a simulação, erros mais claros e comunicação de sensores/atuadores "
        "corrigida.\n\n"
        "Créditos:"
    ),
}

_ES = {
    "menu_file": "Proyecto", "data_folder": "Carpeta de datos", "choose_folder": "Elegir carpeta…",
    "save": "Guardar", "saved": "Guardado.", "reload": "Recargar",
    "import_globals": "Importar globales…", "import_csv": "Importar CSV…", "mappings": "Asignaciones",
    "add": "Añadir", "update": "Actualizar", "delete": "Eliminar", "duplicate": "Duplicar",
    "direction": "Dirección", "group": "Grupo Factory I/O", "type": "Tipo", "address": "Dirección",
    "sysmac_name": "Variable Sysmac", "to_sysmac": "Factory → Sysmac (sensor)",
    "from_sysmac": "Sysmac → Factory (actuador)", "settings": "Ajustes", "backend": "Modo de comunicación",
    "poll_ms": "Intervalo de sondeo (ms)", "globals_file": "Archivo de globales",
    "modbus_host": "Host Modbus", "modbus_port": "Puerto Modbus", "modbus_unit": "Unit ID Modbus",
    "modbus_timeout": "Timeout Modbus (s)", "appearance": "Apariencia", "light": "Claro", "dark": "Oscuro",
    "system": "Sistema", "language": "Idioma", "test_sysmac": "Probar Sysmac", "test_factory": "Probar Factory I/O",
    "start_bridge": "Iniciar simulación", "stop_bridge": "Detener simulación",
    "bridge_running": "Simulación en marcha.", "bridge_stopped": "Simulación detenida.", "log": "Registro",
    "no_folder": "Elige primero una carpeta de datos.", "name_required": "El nombre de la variable Sysmac es obligatorio.",
    "ascii_only": "Usa solo caracteres ASCII (sin ç, ã, é…) en el nombre Sysmac.",
    "addr_int": "La dirección debe ser un entero ≥ 0.", "select_row": "Selecciona primero una fila.",
    "yes": "Sí", "no": "No", "ready": "Listo.", "error": "Error", "warning": "Aviso", "info": "Información",
    "count_mappings": "{n} asignaciones", "confirm_delete": "¿Eliminar la asignación seleccionada?",
    "comm_help": "Modos de comunicación",
}

_FR = {
    "menu_file": "Projet", "data_folder": "Dossier de données", "choose_folder": "Choisir un dossier…",
    "save": "Enregistrer", "saved": "Enregistré.", "reload": "Recharger",
    "import_globals": "Importer les globales…", "import_csv": "Importer CSV…", "mappings": "Correspondances",
    "add": "Ajouter", "update": "Mettre à jour", "delete": "Supprimer", "duplicate": "Dupliquer",
    "direction": "Direction", "group": "Groupe Factory I/O", "type": "Type", "address": "Adresse",
    "sysmac_name": "Variable Sysmac", "to_sysmac": "Factory → Sysmac (capteur)",
    "from_sysmac": "Sysmac → Factory (actionneur)", "settings": "Paramètres", "backend": "Mode de communication",
    "poll_ms": "Intervalle (ms)", "globals_file": "Fichier des globales", "modbus_host": "Hôte Modbus",
    "modbus_port": "Port Modbus", "modbus_unit": "Unit ID Modbus", "modbus_timeout": "Timeout Modbus (s)",
    "appearance": "Apparence", "light": "Clair", "dark": "Sombre", "system": "Système", "language": "Langue",
    "test_sysmac": "Tester Sysmac", "test_factory": "Tester Factory I/O", "start_bridge": "Démarrer la simulation",
    "stop_bridge": "Arrêter la simulation", "bridge_running": "Simulation en cours.",
    "bridge_stopped": "Simulation arrêtée.", "log": "Journal", "no_folder": "Choisissez d'abord un dossier.",
    "name_required": "Le nom de la variable Sysmac est requis.",
    "ascii_only": "Utilisez uniquement de l'ASCII (pas de ç, ã, é…).",
    "addr_int": "L'adresse doit être un entier ≥ 0.", "select_row": "Sélectionnez d'abord une ligne.",
    "yes": "Oui", "no": "Non", "ready": "Prêt.", "error": "Erreur", "warning": "Avertissement", "info": "Information",
    "count_mappings": "{n} correspondances", "confirm_delete": "Supprimer la correspondance sélectionnée ?",
    "comm_help": "Modes de communication",
}

_DE = {
    "menu_file": "Projekt", "data_folder": "Datenordner", "choose_folder": "Ordner wählen…",
    "save": "Speichern", "saved": "Gespeichert.", "reload": "Neu laden",
    "import_globals": "Globale importieren…", "import_csv": "CSV importieren…", "mappings": "Zuordnungen",
    "add": "Hinzufügen", "update": "Aktualisieren", "delete": "Löschen", "duplicate": "Duplizieren",
    "direction": "Richtung", "group": "Factory-I/O-Gruppe", "type": "Typ", "address": "Adresse",
    "sysmac_name": "Sysmac-Variable", "to_sysmac": "Factory → Sysmac (Sensor)",
    "from_sysmac": "Sysmac → Factory (Aktor)", "settings": "Einstellungen", "backend": "Kommunikationsmodus",
    "poll_ms": "Abfrageintervall (ms)", "globals_file": "Globals-Datei", "modbus_host": "Modbus-Host",
    "modbus_port": "Modbus-Port", "modbus_unit": "Modbus-Unit-ID", "modbus_timeout": "Modbus-Timeout (s)",
    "appearance": "Darstellung", "light": "Hell", "dark": "Dunkel", "system": "System", "language": "Sprache",
    "test_sysmac": "Sysmac testen", "test_factory": "Factory I/O testen", "start_bridge": "Simulation starten",
    "stop_bridge": "Simulation stoppen", "bridge_running": "Simulation läuft.",
    "bridge_stopped": "Simulation gestoppt.", "log": "Protokoll", "no_folder": "Zuerst einen Datenordner wählen.",
    "name_required": "Der Sysmac-Variablenname ist erforderlich.",
    "ascii_only": "Nur ASCII verwenden (kein ç, ã, é…).", "addr_int": "Adresse muss eine ganze Zahl ≥ 0 sein.",
    "select_row": "Zuerst eine Zeile auswählen.", "yes": "Ja", "no": "Nein", "ready": "Bereit.",
    "error": "Fehler", "warning": "Warnung", "info": "Information",
    "count_mappings": "{n} Zuordnungen", "confirm_delete": "Ausgewählte Zuordnung löschen?",
    "comm_help": "Kommunikationsmodi",
}

_IT = {
    "menu_file": "Progetto", "data_folder": "Cartella dati", "choose_folder": "Scegli cartella…",
    "save": "Salva", "saved": "Salvato.", "reload": "Ricarica", "import_globals": "Importa globali…",
    "import_csv": "Importa CSV…", "mappings": "Mappature", "add": "Aggiungi", "update": "Aggiorna",
    "delete": "Elimina", "duplicate": "Duplica", "direction": "Direzione", "group": "Gruppo Factory I/O",
    "type": "Tipo", "address": "Indirizzo", "sysmac_name": "Variabile Sysmac",
    "to_sysmac": "Factory → Sysmac (sensore)", "from_sysmac": "Sysmac → Factory (attuatore)",
    "settings": "Impostazioni", "backend": "Modalità di comunicazione", "poll_ms": "Intervallo (ms)",
    "globals_file": "File globali", "modbus_host": "Host Modbus", "modbus_port": "Porta Modbus",
    "modbus_unit": "Unit ID Modbus", "modbus_timeout": "Timeout Modbus (s)", "appearance": "Aspetto",
    "light": "Chiaro", "dark": "Scuro", "system": "Sistema", "language": "Lingua", "test_sysmac": "Prova Sysmac",
    "test_factory": "Prova Factory I/O", "start_bridge": "Avvia simulazione", "stop_bridge": "Ferma simulazione",
    "bridge_running": "Simulazione in corso.", "bridge_stopped": "Simulazione fermata.", "log": "Registro",
    "no_folder": "Scegli prima una cartella dati.", "name_required": "Il nome della variabile Sysmac è obbligatorio.",
    "ascii_only": "Usa solo ASCII (niente ç, ã, é…).", "addr_int": "L'indirizzo deve essere un intero ≥ 0.",
    "select_row": "Seleziona prima una riga.", "yes": "Sì", "no": "No", "ready": "Pronto.",
    "error": "Errore", "warning": "Avviso", "info": "Informazione",
    "count_mappings": "{n} mappature", "confirm_delete": "Eliminare la mappatura selezionata?",
    "comm_help": "Modalità di comunicazione",
}

_NL = {
    "menu_file": "Project", "data_folder": "Datamap", "choose_folder": "Map kiezen…", "save": "Opslaan",
    "saved": "Opgeslagen.", "reload": "Herladen", "import_globals": "Globals importeren…",
    "import_csv": "CSV importeren…", "mappings": "Koppelingen", "add": "Toevoegen", "update": "Bijwerken",
    "delete": "Verwijderen", "duplicate": "Dupliceren", "direction": "Richting", "group": "Factory I/O-groep",
    "type": "Type", "address": "Adres", "sysmac_name": "Sysmac-variabele", "to_sysmac": "Factory → Sysmac (sensor)",
    "from_sysmac": "Sysmac → Factory (actuator)", "settings": "Instellingen", "backend": "Communicatiemodus",
    "poll_ms": "Pollinterval (ms)", "globals_file": "Globals-bestand", "modbus_host": "Modbus-host",
    "modbus_port": "Modbus-poort", "modbus_unit": "Modbus-unit-ID", "modbus_timeout": "Modbus-timeout (s)",
    "appearance": "Weergave", "light": "Licht", "dark": "Donker", "system": "Systeem", "language": "Taal",
    "test_sysmac": "Sysmac testen", "test_factory": "Factory I/O testen", "start_bridge": "Simulatie starten",
    "stop_bridge": "Simulatie stoppen", "bridge_running": "Simulatie actief.", "bridge_stopped": "Simulatie gestopt.",
    "log": "Logboek", "no_folder": "Kies eerst een datamap.", "name_required": "Sysmac-variabelenaam is verplicht.",
    "ascii_only": "Gebruik alleen ASCII (geen ç, ã, é…).", "addr_int": "Adres moet een geheel getal ≥ 0 zijn.",
    "select_row": "Selecteer eerst een rij.", "yes": "Ja", "no": "Nee", "ready": "Gereed.",
    "error": "Fout", "warning": "Waarschuwing", "info": "Informatie",
    "count_mappings": "{n} koppelingen", "confirm_delete": "Geselecteerde koppeling verwijderen?",
    "comm_help": "Communicatiemodi",
}

_PL = {
    "menu_file": "Projekt", "data_folder": "Folder danych", "choose_folder": "Wybierz folder…",
    "save": "Zapisz", "saved": "Zapisano.", "reload": "Przeładuj", "import_globals": "Importuj globalne…",
    "import_csv": "Importuj CSV…", "mappings": "Mapowania", "add": "Dodaj", "update": "Aktualizuj",
    "delete": "Usuń", "duplicate": "Duplikuj", "direction": "Kierunek", "group": "Grupa Factory I/O",
    "type": "Typ", "address": "Adres", "sysmac_name": "Zmienna Sysmac", "to_sysmac": "Factory → Sysmac (czujnik)",
    "from_sysmac": "Sysmac → Factory (siłownik)", "settings": "Ustawienia", "backend": "Tryb komunikacji",
    "poll_ms": "Interwał (ms)", "globals_file": "Plik globalnych", "modbus_host": "Host Modbus",
    "modbus_port": "Port Modbus", "modbus_unit": "Modbus Unit ID", "modbus_timeout": "Timeout Modbus (s)",
    "appearance": "Wygląd", "light": "Jasny", "dark": "Ciemny", "system": "System", "language": "Język",
    "test_sysmac": "Testuj Sysmac", "test_factory": "Testuj Factory I/O", "start_bridge": "Uruchom symulację",
    "stop_bridge": "Zatrzymaj symulację", "bridge_running": "Symulacja działa.", "bridge_stopped": "Symulacja zatrzymana.",
    "log": "Dziennik", "no_folder": "Najpierw wybierz folder danych.", "name_required": "Nazwa zmiennej Sysmac jest wymagana.",
    "ascii_only": "Używaj tylko ASCII (bez ç, ã, é…).", "addr_int": "Adres musi być liczbą całkowitą ≥ 0.",
    "select_row": "Najpierw zaznacz wiersz.", "yes": "Tak", "no": "Nie", "ready": "Gotowe.",
    "error": "Błąd", "warning": "Ostrzeżenie", "info": "Informacja",
    "count_mappings": "{n} mapowań", "confirm_delete": "Usunąć zaznaczone mapowanie?",
    "comm_help": "Tryby komunikacji",
}

# Galician and Catalan reuse Spanish/Portuguese bases with a few tweaks.
_GL = dict(_PT)
_GL.update({"save": "Gardar", "saved": "Gardado.", "language": "Idioma", "yes": "Si", "no": "Non",
            "settings": "Axustes", "appearance": "Aparencia", "dark": "Escuro", "light": "Claro"})
_CA = dict(_ES)
_CA.update({"save": "Desar", "saved": "Desat.", "yes": "Sí", "no": "No", "settings": "Configuració",
            "appearance": "Aparença", "language": "Idioma", "light": "Clar", "dark": "Fosc"})

_TABLES = {
    "en": _EN, "pt": _PT, "es": _ES, "fr": _FR, "de": _DE,
    "it": _IT, "nl": _NL, "pl": _PL, "gl": _GL, "ca": _CA,
}

# --------------------------------------------------------------------------- #
# Completes the newer keys (paste-globals dialog, Help/About, errors, etc.) for
# every language and adds Chinese. Missing keys still fall back to English.
# A condensed but complete help text is provided per language.
# --------------------------------------------------------------------------- #
def _help(intro, qs, btns, comm, errs):
    return (intro + "\n\n" + qs + "\n\n" + btns + "\n\n" + comm + "\n\n" + errs)

_SUPP = {
    "es": {
        "export_csv": "Exportar CSV…", "paste_globals": "Pegar globales…",
        "paste_globals_title": "Pegar variables globales exportadas",
        "paste_globals_hint": "Pega el texto exportado de Sysmac Studio (Host / Name / Datatype, separado por tabulaciones). Se guardará como archivo de globales en la carpeta de datos.",
        "zoom_in": "Zoom +", "zoom_out": "Zoom −", "zoom_reset": "Restablecer zoom",
        "menu_about": "Acerca de", "menu_help": "Ayuda", "creators": "Creadores",
        "close": "Cerrar", "open_github": "Abrir GitHub", "exported_csv": "{n} asignaciones exportadas a {path}",
        "bridge_error_title": "Error de simulación", "bridge_warn_title": "Aviso",
        "help_title": "Ayuda — cómo usar", "about_title": "Acerca de Sysmac I/O Link",
        "import_replace_confirm": "Importar reemplaza las {n} asignación(es) actuales. ¿Continuar?",
        "confirm_delete_n": "¿Eliminar {n} asignación(es) seleccionada(s)?",
        "driver_not_bridged": "este controlador de Factory I/O habla con otro PLC y no lo transporta este puente. Para Omron Sysmac usa 'None (SDK)' o 'Modbus TCP/IP Server'.",
        "err_not_recognized": "El simulador Sysmac no reconoce esta variable. El proyecto en ejecución probablemente no es el de estas asignaciones, o la variable no está publicada (Network Publish). Ejecuta el proyecto correcto y reexporta las globales.",
        "err_not_writable": "El simulador Sysmac rechazó escribir esta variable. Seguramente no es escribible por red (ligada a una entrada de E/S, solo lectura o miembro de array). Usa una global publicada del tipo correcto (BOOL/INT/REAL).",
        "err_no_data": "El simulador Sysmac no devolvió datos para esta variable. Confirma que la simulación está en marcha y la variable publicada.",
        "help_body": _help(
            "QUÉ HACE\nConecta Factory I/O y el simulador de PLC Omron Sysmac: lee Factory I/O y escribe en variables Sysmac (sensores), y lee Sysmac y escribe en Factory I/O (actuadores).",
            "INICIO RÁPIDO\n1) Elegir carpeta de datos. 2) Importar/Pegar globales. 3) Añadir asignaciones (la dirección se fija por el grupo). 4) Elegir modo de comunicación y poner el driver en Factory I/O. 5) Ejecutar el PLC en Sysmac Studio y pulsar Iniciar.",
            "BOTONES\nGuardar/Recargar config; Importar CSV (REEMPLAZA)/Exportar CSV; Importar/Pegar globales; Probar Sysmac/Factory (pruebas reales); Iniciar/Detener; A+/A− zoom; Idioma/Apariencia. Tabla: buscar filtra, duplicados resaltados, selección múltiple + Eliminar.",
            "COMUNICACIÓN\nNone (SDK) = driver 'None' en Factory I/O (recomendado). Modbus TCP/IP Server = driver Modbus en Factory I/O. Otros drivers se listan pero no los transporta el puente.",
            "ERRORES\n'no reconoce la variable' → proyecto/publicación. 'fuera de ASCII' (ç) → renombrar. 'Invalid parameter' al escribir → la variable no es escribible por red; usa una global publicada."),
        "about_body": "Sysmac I/O Link — puente entre Factory I/O y el simulador de PLC Omron Sysmac. Versión optimizada: apertura rápida, menos CPU, errores claros y comunicación corregida.\n\nCréditos:",
    },
    "fr": {
        "export_csv": "Exporter CSV…", "paste_globals": "Coller les globales…",
        "paste_globals_title": "Coller les variables globales exportées",
        "paste_globals_hint": "Collez le texte exporté de Sysmac Studio (Host / Name / Datatype, séparés par tabulations). Il sera enregistré comme fichier de globales dans le dossier de données.",
        "zoom_in": "Zoom +", "zoom_out": "Zoom −", "zoom_reset": "Réinitialiser le zoom",
        "menu_about": "À propos", "menu_help": "Aide", "creators": "Créateurs",
        "close": "Fermer", "open_github": "Ouvrir GitHub", "exported_csv": "{n} correspondances exportées vers {path}",
        "bridge_error_title": "Erreur de simulation", "bridge_warn_title": "Avertissement",
        "help_title": "Aide — comment utiliser", "about_title": "À propos de Sysmac I/O Link",
        "import_replace_confirm": "L'importation remplace les {n} correspondance(s) actuelles. Continuer ?",
        "confirm_delete_n": "Supprimer {n} correspondance(s) sélectionnée(s) ?",
        "driver_not_bridged": "ce pilote Factory I/O communique avec un autre automate et n'est pas transporté par le pont Sysmac. Pour Omron Sysmac, utilisez 'None (SDK)' ou 'Modbus TCP/IP Server'.",
        "err_not_recognized": "Le simulateur Sysmac ne reconnaît pas cette variable. Le projet en cours n'est probablement pas celui de ces correspondances, ou la variable n'est pas publiée (Network Publish). Lancez le bon projet et réexportez ses globales.",
        "err_not_writable": "Le simulateur Sysmac a refusé d'écrire cette variable. Elle n'est sans doute pas accessible en écriture par le réseau (liée à une entrée d'E/S, en lecture seule, ou membre d'un tableau). Utilisez une globale publiée du bon type (BOOL/INT/REAL).",
        "err_no_data": "Le simulateur Sysmac n'a renvoyé aucune donnée pour cette variable. Vérifiez que la simulation tourne et que la variable est publiée.",
        "help_body": _help(
            "CE QUE FAIT L'APP\nRelie Factory I/O et le simulateur d'automate Omron Sysmac : lit Factory I/O et écrit dans des variables Sysmac (capteurs), et lit Sysmac et écrit dans Factory I/O (actionneurs).",
            "DÉMARRAGE RAPIDE\n1) Choisir le dossier de données. 2) Importer/Coller les globales. 3) Ajouter des correspondances (la direction suit le groupe). 4) Choisir le mode de communication et régler le pilote dans Factory I/O. 5) Lancer l'automate dans Sysmac Studio puis Démarrer.",
            "BOUTONS\nEnregistrer/Recharger ; Importer CSV (REMPLACE)/Exporter CSV ; Importer/Coller globales ; Tester Sysmac/Factory (tests réels) ; Démarrer/Arrêter ; A+/A− zoom ; Langue/Apparence. Table : la recherche filtre, doublons surlignés, sélection multiple + Supprimer.",
            "COMMUNICATION\nNone (SDK) = pilote 'None' dans Factory I/O (recommandé). Modbus TCP/IP Server = pilote Modbus dans Factory I/O. Les autres pilotes sont listés mais non transportés par le pont.",
            "ERREURS\n'ne reconnaît pas la variable' → projet/publication. 'hors ASCII' (ç) → renommer. 'Invalid parameter' à l'écriture → variable non inscriptible par réseau ; utilisez une globale publiée."),
        "about_body": "Sysmac I/O Link — pont entre Factory I/O et le simulateur d'automate Omron Sysmac. Version optimisée : ouverture rapide, moins de CPU, erreurs claires, communication corrigée.\n\nCrédits :",
    },
    "de": {
        "export_csv": "CSV exportieren…", "paste_globals": "Globale einfügen…",
        "paste_globals_title": "Exportierte globale Variablen einfügen",
        "paste_globals_hint": "Fügen Sie den aus Sysmac Studio exportierten Text ein (Host / Name / Datatype, tabgetrennt). Er wird als Globals-Datei im Datenordner gespeichert.",
        "zoom_in": "Zoom +", "zoom_out": "Zoom −", "zoom_reset": "Zoom zurücksetzen",
        "menu_about": "Über", "menu_help": "Hilfe", "creators": "Autoren",
        "close": "Schließen", "open_github": "GitHub öffnen", "exported_csv": "{n} Zuordnungen nach {path} exportiert",
        "bridge_error_title": "Simulationsfehler", "bridge_warn_title": "Warnung",
        "help_title": "Hilfe — Bedienung", "about_title": "Über Sysmac I/O Link",
        "import_replace_confirm": "Der Import ersetzt die aktuellen {n} Zuordnung(en). Fortfahren?",
        "confirm_delete_n": "{n} ausgewählte Zuordnung(en) löschen?",
        "driver_not_bridged": "dieser Factory-I/O-Treiber spricht mit einer anderen SPS und wird von dieser Bridge nicht übertragen. Für Omron Sysmac 'None (SDK)' oder 'Modbus TCP/IP Server' verwenden.",
        "err_not_recognized": "Der Sysmac-Simulator kennt diese Variable nicht. Das laufende Projekt ist vermutlich nicht das dieser Zuordnungen, oder die Variable ist nicht publiziert (Network Publish). Richtiges Projekt starten und Globals neu exportieren.",
        "err_not_writable": "Der Sysmac-Simulator hat das Schreiben dieser Variable abgelehnt. Sie ist wohl nicht netzwerk-beschreibbar (an einen E/A-Eingang gebunden, schreibgeschützt oder Array-Element). Eine publizierte Globale des richtigen Typs (BOOL/INT/REAL) verwenden.",
        "err_no_data": "Der Sysmac-Simulator lieferte keine Daten für diese Variable. Prüfen, ob die Simulation läuft und die Variable publiziert ist.",
        "help_body": _help(
            "WAS DIE APP TUT\nVerbindet Factory I/O und den Omron-Sysmac-SPS-Simulator: liest Factory I/O und schreibt in Sysmac-Variablen (Sensoren), und liest Sysmac und schreibt nach Factory I/O (Aktoren).",
            "SCHNELLSTART\n1) Datenordner wählen. 2) Globals importieren/einfügen. 3) Zuordnungen hinzufügen (Richtung folgt der Gruppe). 4) Kommunikationsmodus wählen und Treiber in Factory I/O setzen. 5) SPS in Sysmac Studio starten, dann Start.",
            "SCHALTFLÄCHEN\nSpeichern/Neu laden; CSV importieren (ERSETZT)/exportieren; Globals importieren/einfügen; Sysmac/Factory testen (echte Tests); Start/Stopp; A+/A− Zoom; Sprache/Darstellung. Tabelle: Suche filtert, Duplikate hervorgehoben, Mehrfachauswahl + Löschen.",
            "KOMMUNIKATION\nNone (SDK) = Treiber 'None' in Factory I/O (empfohlen). Modbus TCP/IP Server = Modbus-Treiber in Factory I/O. Andere Treiber werden aufgelistet, aber nicht übertragen.",
            "FEHLER\n'kennt die Variable nicht' → Projekt/Publish. 'außerhalb ASCII' (ç) → umbenennen. 'Invalid parameter' beim Schreiben → Variable nicht netzwerk-beschreibbar; publizierte Globale nutzen."),
        "about_body": "Sysmac I/O Link — Brücke zwischen Factory I/O und dem Omron-Sysmac-SPS-Simulator. Optimierte Version: schnelleres Öffnen, weniger CPU, klare Fehler, korrigierte Kommunikation.\n\nAutoren:",
    },
    "it": {
        "export_csv": "Esporta CSV…", "paste_globals": "Incolla globali…",
        "paste_globals_title": "Incolla le variabili globali esportate",
        "paste_globals_hint": "Incolla il testo esportato da Sysmac Studio (Host / Name / Datatype, separato da tab). Sarà salvato come file globali nella cartella dati.",
        "zoom_in": "Zoom +", "zoom_out": "Zoom −", "zoom_reset": "Reimposta zoom",
        "menu_about": "Informazioni", "menu_help": "Aiuto", "creators": "Autori",
        "close": "Chiudi", "open_github": "Apri GitHub", "exported_csv": "{n} mappature esportate in {path}",
        "bridge_error_title": "Errore di simulazione", "bridge_warn_title": "Avviso",
        "help_title": "Aiuto — come usare", "about_title": "Informazioni su Sysmac I/O Link",
        "import_replace_confirm": "L'importazione sostituisce le {n} mappature attuali. Continuare?",
        "confirm_delete_n": "Eliminare {n} mappatura/e selezionata/e?",
        "driver_not_bridged": "questo driver Factory I/O comunica con un altro PLC e non è trasportato da questo ponte. Per Omron Sysmac usa 'None (SDK)' o 'Modbus TCP/IP Server'.",
        "err_not_recognized": "Il simulatore Sysmac non riconosce questa variabile. Il progetto in esecuzione probabilmente non è quello di queste mappature, o la variabile non è pubblicata (Network Publish). Avvia il progetto giusto e riesporta le globali.",
        "err_not_writable": "Il simulatore Sysmac ha rifiutato di scrivere questa variabile. Probabilmente non è scrivibile via rete (legata a un ingresso I/O, sola lettura o membro di array). Usa una globale pubblicata del tipo giusto (BOOL/INT/REAL).",
        "err_no_data": "Il simulatore Sysmac non ha restituito dati per questa variabile. Verifica che la simulazione sia in esecuzione e la variabile pubblicata.",
        "help_body": _help(
            "COSA FA\nCollega Factory I/O e il simulatore PLC Omron Sysmac: legge Factory I/O e scrive nelle variabili Sysmac (sensori), e legge Sysmac e scrive in Factory I/O (attuatori).",
            "AVVIO RAPIDO\n1) Scegli la cartella dati. 2) Importa/Incolla globali. 3) Aggiungi mappature (la direzione segue il gruppo). 4) Scegli il modo di comunicazione e imposta il driver in Factory I/O. 5) Avvia il PLC in Sysmac Studio, poi Avvia.",
            "PULSANTI\nSalva/Ricarica; Importa CSV (SOSTITUISCE)/Esporta CSV; Importa/Incolla globali; Prova Sysmac/Factory (test reali); Avvia/Ferma; A+/A− zoom; Lingua/Aspetto. Tabella: ricerca filtra, duplicati evidenziati, selezione multipla + Elimina.",
            "COMUNICAZIONE\nNone (SDK) = driver 'None' in Factory I/O (consigliato). Modbus TCP/IP Server = driver Modbus in Factory I/O. Altri driver sono elencati ma non trasportati.",
            "ERRORI\n'non riconosce la variabile' → progetto/pubblicazione. 'fuori ASCII' (ç) → rinomina. 'Invalid parameter' in scrittura → variabile non scrivibile via rete; usa una globale pubblicata."),
        "about_body": "Sysmac I/O Link — ponte tra Factory I/O e il simulatore PLC Omron Sysmac. Versione ottimizzata: apertura rapida, meno CPU, errori chiari, comunicazione corretta.\n\nAutori:",
    },
    "nl": {
        "export_csv": "CSV exporteren…", "paste_globals": "Globals plakken…",
        "paste_globals_title": "Geëxporteerde globale variabelen plakken",
        "paste_globals_hint": "Plak de uit Sysmac Studio geëxporteerde tekst (Host / Name / Datatype, tab-gescheiden). Wordt opgeslagen als globals-bestand in de datamap.",
        "zoom_in": "Zoom +", "zoom_out": "Zoom −", "zoom_reset": "Zoom herstellen",
        "menu_about": "Over", "menu_help": "Help", "creators": "Makers",
        "close": "Sluiten", "open_github": "GitHub openen", "exported_csv": "{n} koppelingen geëxporteerd naar {path}",
        "bridge_error_title": "Simulatiefout", "bridge_warn_title": "Waarschuwing",
        "help_title": "Help — gebruik", "about_title": "Over Sysmac I/O Link",
        "import_replace_confirm": "Importeren vervangt de huidige {n} koppeling(en). Doorgaan?",
        "confirm_delete_n": "{n} geselecteerde koppeling(en) verwijderen?",
        "driver_not_bridged": "deze Factory I/O-driver praat met een andere PLC en wordt niet door deze brug vervoerd. Gebruik voor Omron Sysmac 'None (SDK)' of 'Modbus TCP/IP Server'.",
        "err_not_recognized": "De Sysmac-simulator kent deze variabele niet. Het draaiende project is waarschijnlijk niet dat van deze koppelingen, of de variabele is niet gepubliceerd (Network Publish). Start het juiste project en exporteer de globals opnieuw.",
        "err_not_writable": "De Sysmac-simulator weigerde deze variabele te schrijven. Waarschijnlijk niet via netwerk schrijfbaar (gekoppeld aan een I/O-ingang, alleen-lezen of array-lid). Gebruik een gepubliceerde global van het juiste type (BOOL/INT/REAL).",
        "err_no_data": "De Sysmac-simulator gaf geen data voor deze variabele. Controleer of de simulatie draait en de variabele gepubliceerd is.",
        "help_body": _help(
            "WAT DEZE APP DOET\nVerbindt Factory I/O en de Omron Sysmac PLC-simulator: leest Factory I/O en schrijft naar Sysmac-variabelen (sensoren), en leest Sysmac en schrijft naar Factory I/O (actuatoren).",
            "SNELSTART\n1) Kies de datamap. 2) Globals importeren/plakken. 3) Koppelingen toevoegen (richting volgt de groep). 4) Communicatiemodus kiezen en driver in Factory I/O instellen. 5) PLC in Sysmac Studio starten, dan Start.",
            "KNOPPEN\nOpslaan/Herladen; CSV importeren (VERVANGT)/exporteren; Globals importeren/plakken; Sysmac/Factory testen (echte tests); Start/Stop; A+/A− zoom; Taal/Weergave. Tabel: zoeken filtert, duplicaten gemarkeerd, meervoudige selectie + Verwijderen.",
            "COMMUNICATIE\nNone (SDK) = driver 'None' in Factory I/O (aanbevolen). Modbus TCP/IP Server = Modbus-driver in Factory I/O. Andere drivers worden vermeld maar niet vervoerd.",
            "FOUTEN\n'kent de variabele niet' → project/publicatie. 'buiten ASCII' (ç) → hernoemen. 'Invalid parameter' bij schrijven → variabele niet via netwerk schrijfbaar; gebruik een gepubliceerde global."),
        "about_body": "Sysmac I/O Link — brug tussen Factory I/O en de Omron Sysmac PLC-simulator. Geoptimaliseerde versie: sneller openen, minder CPU, duidelijke fouten, gecorrigeerde communicatie.\n\nMakers:",
    },
    "pl": {
        "export_csv": "Eksportuj CSV…", "paste_globals": "Wklej globalne…",
        "paste_globals_title": "Wklej wyeksportowane zmienne globalne",
        "paste_globals_hint": "Wklej tekst wyeksportowany z Sysmac Studio (Host / Name / Datatype, oddzielone tabulacją). Zostanie zapisany jako plik globalnych w folderze danych.",
        "zoom_in": "Zoom +", "zoom_out": "Zoom −", "zoom_reset": "Resetuj zoom",
        "menu_about": "O programie", "menu_help": "Pomoc", "creators": "Twórcy",
        "close": "Zamknij", "open_github": "Otwórz GitHub", "exported_csv": "Wyeksportowano {n} mapowań do {path}",
        "bridge_error_title": "Błąd symulacji", "bridge_warn_title": "Ostrzeżenie",
        "help_title": "Pomoc — jak używać", "about_title": "O programie Sysmac I/O Link",
        "import_replace_confirm": "Import zastąpi obecne {n} mapowań. Kontynuować?",
        "confirm_delete_n": "Usunąć {n} zaznaczonych mapowań?",
        "driver_not_bridged": "ten sterownik Factory I/O komunikuje się z innym PLC i nie jest przenoszony przez ten most. Dla Omron Sysmac użyj 'None (SDK)' lub 'Modbus TCP/IP Server'.",
        "err_not_recognized": "Symulator Sysmac nie rozpoznaje tej zmiennej. Uruchomiony projekt prawdopodobnie nie jest tym, do którego należą te mapowania, albo zmienna nie jest opublikowana (Network Publish). Uruchom właściwy projekt i ponownie wyeksportuj globalne.",
        "err_not_writable": "Symulator Sysmac odmówił zapisu tej zmiennej. Prawdopodobnie nie jest zapisywalna przez sieć (powiązana z wejściem I/O, tylko do odczytu lub element tablicy). Użyj opublikowanej zmiennej globalnej właściwego typu (BOOL/INT/REAL).",
        "err_no_data": "Symulator Sysmac nie zwrócił danych dla tej zmiennej. Sprawdź, czy symulacja działa i zmienna jest opublikowana.",
        "help_body": _help(
            "CO ROBI APLIKACJA\nŁączy Factory I/O i symulator PLC Omron Sysmac: czyta Factory I/O i zapisuje do zmiennych Sysmac (czujniki) oraz czyta Sysmac i zapisuje do Factory I/O (siłowniki).",
            "SZYBKI START\n1) Wybierz folder danych. 2) Importuj/Wklej globalne. 3) Dodaj mapowania (kierunek wg grupy). 4) Wybierz tryb komunikacji i ustaw sterownik w Factory I/O. 5) Uruchom PLC w Sysmac Studio, potem Uruchom.",
            "PRZYCISKI\nZapisz/Przeładuj; Importuj CSV (ZASTĘPUJE)/Eksportuj CSV; Importuj/Wklej globalne; Testuj Sysmac/Factory (realne testy); Uruchom/Zatrzymaj; A+/A− zoom; Język/Wygląd. Tabela: szukaj filtruje, duplikaty podświetlone, wielokrotny wybór + Usuń.",
            "KOMUNIKACJA\nNone (SDK) = sterownik 'None' w Factory I/O (zalecane). Modbus TCP/IP Server = sterownik Modbus w Factory I/O. Inne sterowniki są wymienione, ale nieprzenoszone.",
            "BŁĘDY\n'nie rozpoznaje zmiennej' → projekt/publikacja. 'poza ASCII' (ç) → zmień nazwę. 'Invalid parameter' przy zapisie → zmienna niezapisywalna przez sieć; użyj opublikowanej globalnej."),
        "about_body": "Sysmac I/O Link — most między Factory I/O a symulatorem PLC Omron Sysmac. Wersja zoptymalizowana: szybsze otwieranie, mniej CPU, jasne błędy, poprawiona komunikacja.\n\nTwórcy:",
    },
}
# Galician/Catalan: base on PT/ES translations already, just fill remaining EN-only keys.
_SUPP["gl"] = dict(_SUPP["es"]); _SUPP["gl"].update({
    "save_": "Gardar", "menu_help": "Axuda", "menu_about": "Acerca de", "creators": "Creadores",
    "close": "Pechar", "help_title": "Axuda — como usar",
})
_SUPP["ca"] = dict(_SUPP["es"]); _SUPP["ca"].update({
    "menu_help": "Ajuda", "menu_about": "Sobre", "creators": "Creadors", "close": "Tancar",
    "help_title": "Ajuda — com usar",
})

_ZH = {
    "app_title": "Sysmac I/O Link", "choose_folder": "选择文件夹…", "save": "保存", "saved": "已保存。",
    "reload": "重新载入", "import_globals": "导入全局变量…", "import_csv": "导入 CSV…", "export_csv": "导出 CSV…",
    "paste_globals": "粘贴全局变量…", "paste_globals_title": "粘贴导出的全局变量",
    "paste_globals_hint": "粘贴从 Sysmac Studio 导出的文本（Host / Name / Datatype，以制表符分隔）。将作为全局变量文件保存到数据文件夹。",
    "mappings": "映射", "add": "新增", "update": "更新", "delete": "删除", "direction": "方向",
    "group": "Factory I/O 组", "type": "类型", "address": "地址", "sysmac_name": "Sysmac 变量",
    "to_sysmac": "Factory → Sysmac（传感器）", "from_sysmac": "Sysmac → Factory（执行器）",
    "settings": "设置", "backend": "通信模式", "poll_ms": "轮询周期 (ms)", "globals_file": "全局变量文件",
    "modbus_host": "Modbus 主机", "modbus_port": "Modbus 端口", "appearance": "外观",
    "light": "浅色", "dark": "深色", "system": "系统", "language": "语言",
    "test_sysmac": "测试 Sysmac", "test_factory": "测试 Factory I/O",
    "start_bridge": "开始仿真", "stop_bridge": "停止仿真", "bridge_running": "仿真运行中。",
    "bridge_stopped": "仿真已停止。", "log": "日志", "ok": "确定", "error": "错误", "warning": "警告",
    "info": "信息", "yes": "是", "no": "否", "ready": "就绪。",
    "no_folder": "请先选择数据文件夹。", "name_required": "需要 Sysmac 变量名称。",
    "ascii_only": "Sysmac 名称只能使用 ASCII 字符（不能有 ç、ã、é…）。",
    "addr_int": "地址必须是 ≥ 0 的整数。", "select_row": "请先在表格中选择一行。",
    "driver_hint_sdk": "Factory I/O 的 I/O 驱动必须设为 'None'（原生 SDK 内存映射）。",
    "driver_hint_modbus": "Factory I/O 的 I/O 驱动必须设为 'Modbus TCP/IP Server'。",
    "count_mappings": "{n} 个映射", "confirm_delete_n": "删除选中的 {n} 个映射？",
    "import_replace_confirm": "导入将替换当前的 {n} 个映射。继续吗？",
    "loaded_folder": "已从 {path} 载入 {n} 个映射", "globals_set": "全局变量文件已设置：{path}",
    "csv_imported": "已从 CSV 导入 {n} 个映射。", "exported_csv": "已导出 {n} 个映射到 {path}",
    "test_sysmac_ok": "Sysmac 模拟器可访问。", "test_sysmac_fail": "无法访问 Sysmac 模拟器：{err}",
    "test_factory_ok": "Factory I/O 可访问（{mode}）。", "test_factory_fail": "无法访问 Factory I/O：{err}",
    "comm_help": "通信模式", "zoom_in": "放大", "zoom_out": "缩小", "zoom_reset": "重置缩放",
    "menu_about": "关于", "menu_help": "帮助", "creators": "作者", "close": "关闭", "open_github": "打开 GitHub",
    "bridge_error_title": "仿真错误", "bridge_warn_title": "警告",
    "help_title": "帮助 — 使用方法", "about_title": "关于 Sysmac I/O Link",
    "driver_not_bridged": "此 Factory I/O 驱动用于与其他 PLC 通信，本桥接不传输它。Omron Sysmac 请使用 'None (SDK)' 或 'Modbus TCP/IP Server'。",
    "err_not_recognized": "Sysmac 模拟器无法识别此变量。正在运行的项目可能不是这些映射所属的项目，或变量未发布（Network Publish）。请运行正确的项目并重新导出全局变量。",
    "err_not_writable": "Sysmac 模拟器拒绝写入此变量。它很可能无法通过网络写入（绑定到 I/O 输入、只读或数组成员）。请使用正确类型（BOOL/INT/REAL）的已发布全局变量。",
    "err_no_data": "Sysmac 模拟器未返回此变量的数据。请确认仿真正在运行且变量已发布。",
    "help_body": _help(
        "本程序的功能\n在 Factory I/O 与 Omron Sysmac PLC 模拟器之间桥接：读取 Factory I/O 并写入 Sysmac 变量（传感器），读取 Sysmac 并写入 Factory I/O（执行器）。",
        "快速开始\n1) 选择数据文件夹。2) 导入/粘贴全局变量。3) 添加映射（方向随组自动设置）。4) 选择通信模式并在 Factory I/O 中设置对应驱动。5) 在 Sysmac Studio 运行 PLC，然后点击开始仿真。",
        "按钮\n保存/重新载入；导入 CSV（替换）/导出 CSV；导入/粘贴全局变量；测试 Sysmac/Factory（真实测试）；开始/停止；A+/A− 缩放；语言/外观。表格：搜索过滤、重复地址高亮、多选 + 删除。",
        "通信\nNone (SDK) = 在 Factory I/O 设驱动为 'None'（推荐）。Modbus TCP/IP Server = 在 Factory I/O 设 Modbus 驱动。其他驱动仅列出，本桥接不传输。",
        "常见错误\n'无法识别变量' → 项目/发布问题。'非 ASCII'（ç）→ 重命名。写入时 'Invalid parameter' → 变量不能通过网络写入；请改用已发布的全局变量。"),
    "about_body": "Sysmac I/O Link — Factory I/O 与 Omron Sysmac PLC 模拟器之间的桥接。优化版本：大项目打开更快、CPU 更低、错误更清晰、传感器/执行器通信已修正。\n\n作者：",
}

_TABLES["zh"] = _ZH
for _code, _extra in _SUPP.items():
    _TABLES.setdefault(_code, {}).update(_extra)

# A clear, translated lead-in for unexpected file/OS errors (the raw detail is
# appended after it, since OS messages cannot be translated reliably).
_ERR_SIM_NOT_RUNNING = {
    "en": "The Sysmac PLC simulation does not seem to be running. Open the project and press Run in Sysmac Studio's simulator (and load the matching project).",
    "pt": "A simulação do PLC Sysmac não parece estar a correr. Abre o projeto e carrega em Run no simulador do Sysmac Studio (e usa o projeto correto).",
    "es": "La simulación del PLC Sysmac no parece estar en marcha. Abre el proyecto y pulsa Run en el simulador de Sysmac Studio (y usa el proyecto correcto).",
    "fr": "La simulation de l'automate Sysmac ne semble pas active. Ouvrez le projet et cliquez sur Run dans le simulateur de Sysmac Studio (et utilisez le bon projet).",
    "de": "Die Sysmac-SPS-Simulation läuft anscheinend nicht. Öffnen Sie das Projekt und drücken Sie Run im Simulator von Sysmac Studio (und das passende Projekt laden).",
    "it": "La simulazione del PLC Sysmac non sembra in esecuzione. Apri il progetto e premi Run nel simulatore di Sysmac Studio (e usa il progetto corretto).",
    "nl": "De Sysmac PLC-simulatie lijkt niet te draaien. Open het project en klik op Run in de simulator van Sysmac Studio (en gebruik het juiste project).",
    "pl": "Symulacja PLC Sysmac chyba nie działa. Otwórz projekt i kliknij Run w symulatorze Sysmac Studio (i użyj właściwego projektu).",
    "gl": "A simulación do PLC Sysmac non parece estar en marcha. Abre o proxecto e preme Run no simulador de Sysmac Studio (e usa o proxecto correcto).",
    "ca": "La simulació del PLC Sysmac no sembla estar en marxa. Obre el projecte i prem Run al simulador de Sysmac Studio (i fes servir el projecte correcte).",
    "zh": "Sysmac PLC 仿真似乎未在运行。请在 Sysmac Studio 的仿真器中打开项目并点击 Run（并加载正确的项目）。",
}
for _code, _txt in _ERR_SIM_NOT_RUNNING.items():
    _TABLES.setdefault(_code, {}).setdefault("err_sim_not_running", _txt)

_MISC_KEYS = {
    "en": {"confirm_before_delete": "Ask before deleting",
           "multi_select_hint": "Tip: Ctrl/Shift+click selects several rows; Delete key removes them."},
    "pt": {"confirm_before_delete": "Perguntar antes de eliminar",
           "multi_select_hint": "Dica: Ctrl/Shift+clique seleciona várias linhas; a tecla Delete apaga-as."},
    "es": {"confirm_before_delete": "Preguntar antes de eliminar",
           "multi_select_hint": "Consejo: Ctrl/Shift+clic selecciona varias filas; la tecla Supr las elimina."},
    "fr": {"confirm_before_delete": "Demander avant de supprimer",
           "multi_select_hint": "Astuce : Ctrl/Maj+clic sélectionne plusieurs lignes ; la touche Suppr les supprime."},
    "de": {"confirm_before_delete": "Vor dem Löschen fragen",
           "multi_select_hint": "Tipp: Strg/Umschalt+Klick wählt mehrere Zeilen; Entf-Taste löscht sie."},
    "it": {"confirm_before_delete": "Chiedi prima di eliminare",
           "multi_select_hint": "Suggerimento: Ctrl/Maiusc+clic seleziona più righe; il tasto Canc le elimina."},
    "nl": {"confirm_before_delete": "Vragen voor verwijderen",
           "multi_select_hint": "Tip: Ctrl/Shift+klik selecteert meerdere rijen; Delete verwijdert ze."},
    "pl": {"confirm_before_delete": "Pytaj przed usunięciem",
           "multi_select_hint": "Wskazówka: Ctrl/Shift+klik zaznacza wiele wierszy; klawisz Delete je usuwa."},
    "gl": {"confirm_before_delete": "Preguntar antes de eliminar",
           "multi_select_hint": "Consello: Ctrl/Shift+clic selecciona varias filas; a tecla Supr elimínaas."},
    "ca": {"confirm_before_delete": "Preguntar abans d'eliminar",
           "multi_select_hint": "Consell: Ctrl/Maj+clic selecciona diverses files; la tecla Supr les elimina."},
    "zh": {"confirm_before_delete": "删除前询问",
           "multi_select_hint": "提示：Ctrl/Shift+点击可选择多行；按 Delete 键删除。"},
}
for _code, _d in _MISC_KEYS.items():
    _TABLES.setdefault(_code, {}).update(_d)

_ERR_FACTORY_NOT_RUNNING = {
    "en": "Factory I/O is not running. Open Factory I/O, load the scene with the I/O driver set to 'None', and put it in RUN.",
    "pt": "O Factory I/O não está a correr. Abre o Factory I/O, carrega a cena com o driver de I/O em 'None' e põe-no em RUN.",
    "es": "Factory I/O no está en marcha. Abre Factory I/O, carga la escena con el driver de E/S en 'None' y ponlo en RUN.",
    "fr": "Factory I/O n'est pas lancé. Ouvrez Factory I/O, chargez la scène avec le pilote d'E/S sur 'None' et passez en RUN.",
    "de": "Factory I/O läuft nicht. Öffnen Sie Factory I/O, laden Sie die Szene mit dem I/O-Treiber 'None' und schalten Sie auf RUN.",
    "it": "Factory I/O non è in esecuzione. Apri Factory I/O, carica la scena con il driver I/O su 'None' e metti in RUN.",
    "nl": "Factory I/O draait niet. Open Factory I/O, laad de scène met de I/O-driver op 'None' en zet op RUN.",
    "pl": "Factory I/O nie działa. Otwórz Factory I/O, wczytaj scenę ze sterownikiem I/O ustawionym na 'None' i przełącz w RUN.",
    "gl": "Factory I/O non está en marcha. Abre Factory I/O, carga a escena co driver de E/S en 'None' e ponno en RUN.",
    "ca": "Factory I/O no està en marxa. Obre Factory I/O, carrega l'escena amb el driver d'E/S a 'None' i posa'l en RUN.",
    "zh": "Factory I/O 未在运行。请打开 Factory I/O，加载场景并将 I/O 驱动设为 'None'，然后置于 RUN。",
}
for _code, _txt in _ERR_FACTORY_NOT_RUNNING.items():
    _TABLES.setdefault(_code, {}).setdefault("err_factory_not_running", _txt)

_ERR_OP = {
    "en": "The operation could not be completed.",
    "pt": "Não foi possível concluir a operação.",
    "es": "No se pudo completar la operación.",
    "fr": "L'opération n'a pas pu être effectuée.",
    "de": "Der Vorgang konnte nicht abgeschlossen werden.",
    "it": "Impossibile completare l'operazione.",
    "nl": "De bewerking kon niet worden voltooid.",
    "pl": "Nie udało się wykonać operacji.",
    "gl": "Non foi posíbel completar a operación.",
    "ca": "No s'ha pogut completar l'operació.",
    "zh": "操作无法完成。",
}
for _code, _txt in _ERR_OP.items():
    _TABLES.setdefault(_code, {}).setdefault("err_op", _txt)


def tr(lang, key, **fmt):
    table = _TABLES.get(lang, _EN)
    text = table.get(key) or _EN.get(key) or key
    if fmt:
        try:
            return text.format(**fmt)
        except Exception:
            return text
    return text
