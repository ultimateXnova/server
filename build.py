"""Writes the panel files from one description: python build.py"""
import json
import pathlib
import uuid

HERE = pathlib.Path(__file__).parent
REPO = 'https://raw.githubusercontent.com/ultimateXnova/server/main'
IMAGE = 'ghcr.io/ultimatexnova/server:latest'
NAME = 'ultimateXnova'
AUTHOR = 'noreply@ultimatexnova.de'
STAMP = '2026-12-26T00:00:00+00:00'
TEXT = ('Space strategy game for the browser. Web server, PHP and MariaDB run in one container. The database is created '
        'and entered in the configuration by itself, only the administrator is left to create in the browser.')
READY = 'ultimateXnova is ready'
LANGUAGES = {'en': 'English', 'de': 'Deutsch', 'ar': 'العربية', 'bar': 'Boarisch', 'es': 'Español', 'fr': 'Français', 'it': 'Italiano',
             'pl': 'Polski', 'pt': 'Português', 'ru': 'Русский', 'tr': 'Türkçe', 'zh': '中文'}
SCRIPT = '#!/bin/bash\nset -e\nuxn-install /mnt/server "${GAME_VERSION:-latest}"\n'
VARIABLES = [
    ('Version', 'Release of the game: latest or a number such as 2.0.4. Reinstall the server to update, all data stays.',
     'GAME_VERSION', 'latest', ['required', 'string', 'max:20']),
    ('Language', 'Language of the first universe: ' + ', '.join(LANGUAGES),
     'GAME_LANGUAGE', 'en', ['required', 'string', 'in:' + ','.join(LANGUAGES)]),
    ('Time zone', 'Time zone of the server, for example Europe/Berlin',
     'GAME_TIMEZONE', 'UTC', ['required', 'string', 'max:64']),
]


def write(name, text):
    path = HERE / name
    path.parent.mkdir(exist_ok=True)
    path.write_text(text, encoding='utf-8', newline='\n')
    print(name)


def as_json(data):
    return json.dumps(data, ensure_ascii=False, indent=4) + '\n'


# ---- Pterodactyl
write('pterodactyl/egg-ultimatexnova.json', as_json({
    '_comment': 'Written by build.py',
    'meta': {'version': 'PTDL_v2', 'update_url': None},
    'exported_at': STAMP,
    'name': NAME,
    'author': AUTHOR,
    'description': TEXT,
    'features': None,
    'docker_images': {'ultimateXnova': IMAGE},
    'file_denylist': [],
    'startup': 'uxn-start',
    'config': {'files': '{}', 'startup': json.dumps({'done': READY}), 'logs': '{}', 'stop': '^C'},
    'scripts': {'installation': {'script': SCRIPT, 'container': IMAGE, 'entrypoint': 'bash'}},
    'variables': [{'name': n, 'description': d, 'env_variable': e, 'default_value': v, 'user_viewable': True, 'user_editable': True,
                   'rules': '|'.join(r), 'field_type': 'text'} for n, d, e, v, r in VARIABLES],
}))


# ---- Pelican
def quoted(text):
    return "'" + str(text).replace("'", "''") + "'"


def block(text, indent):
    return '|\n' + ''.join(' ' * indent + line + '\n' for line in text.rstrip('\n').split('\n'))


lines = f'''meta:
  version: PLCN_v3
  update_url: {quoted(REPO + '/pelican/egg-ultimatexnova.yaml')}
exported_at: {quoted(STAMP)}
name: {quoted(NAME)}
author: {quoted(AUTHOR)}
uuid: {uuid.uuid5(uuid.NAMESPACE_URL, 'https://github.com/ultimateXnova/server')}
description: {quoted(TEXT)}
tags: {{  }}
features: {{  }}
docker_images:
  ultimateXnova: {quoted(IMAGE)}
file_denylist: {{  }}
startup_commands:
  Default: uxn-start
config:
  files: {{  }}
  startup:
    done: {quoted(READY)}
  logs: {{  }}
  stop: ^C
scripts:
  installation:
    script: {block(SCRIPT, 6)}    container: {quoted(IMAGE)}
    entrypoint: bash
variables:
'''
for number, (n, d, e, v, r) in enumerate(VARIABLES, 1):
    lines += f'''  -
    sort: {number}
    name: {quoted(n)}
    description: {quoted(d)}
    env_variable: {e}
    default_value: {quoted(v)}
    user_viewable: true
    user_editable: true
    rules:
''' + ''.join(f'      - {quoted(x)}\n' for x in r)
write('pelican/egg-ultimatexnova.yaml', lines)

# ---- GameAP
lines = f'''schema_version: "1.0"
game:
  code: "ultimatexnova"
  name: "{NAME}"
  engine: "ultimatexnova"
mods:
  - name: "Default"
    start_cmd_linux: "uxn-start --port {{port}}"
    vars:
'''
for n, d, e, v, r in VARIABLES:
    lines += f'''      - var: "{e}"
        default: "{v}"
        info: "{n}"
        description: {quoted(d)}
'''
    if e == 'GAME_LANGUAGE':
        lines += '        type: "select"\n        options:\n' + ''.join(
            f'          - value: "{code}"\n            label: "{label}"\n' for code, label in LANGUAGES.items())
lines += f'''    metadata:
      docker_image: "{IMAGE}"
      docker_workdir: "/home/container"
      docker_startup_done: "{READY}"
      docker_installation_image: "{IMAGE}"
      docker_installation_entrypoint: "bash"
      docker_installation_script: {block(SCRIPT, 8)}'''
write('gameap/ultimatexnova.gameap.yaml', lines)

# ---- AMP
write('amp/manifest.json', as_json({
    'id': str(uuid.uuid5(uuid.NAMESPACE_URL, 'https://github.com/ultimateXnova/server#amp')),
    'authors': [NAME], 'origin': 'https://github.com/ultimateXnova/server.git', 'url': 'https://github.com/ultimateXnova/server',
    'imagefile': '', 'prefix': 'uXn', 'repotype': 'AppTemplates'}))
write('amp/ultimatexnovaports.json', as_json([
    {'Protocol': 'TCP', 'Port': 8080, 'Name': 'Web Port', 'Description': 'Address of the game in the browser', 'Ref': 'ServerPort'}]))
write('amp/ultimatexnovametaconfig.json', '[]\n')
write('amp/ultimatexnovaupdates.json', as_json([
    {'UpdateStageName': 'Create folder', 'UpdateSourcePlatform': 'Linux', 'UpdateSource': 'CreateDirectory', 'UpdateSourceArgs': '{{$FullBaseDir}}'},
    {'UpdateStageName': 'Download the game', 'UpdateSourcePlatform': 'Linux', 'UpdateSource': 'Executable', 'UpdateSourceData': '/bin/bash',
     'UpdateSourceArgs': '/usr/local/bin/uxn-install "{{$FullBaseDir}}" "{{GameVersion}}"', 'SkipOnFailure': False}]))


def setting(title, text, field, default, kind='text', values=None, category='ultimateXnova:rocket_launch', sub='Game:public:1'):
    return {'DisplayName': title, 'Category': category, 'Subcategory': sub, 'Description': text, 'Keywords': title.lower(),
            'FieldName': field, 'InputType': kind, 'ParamFieldName': field, 'IncludeInCommandLine': False, 'DefaultValue': default,
            'EnumValues': values or {}}


write('amp/ultimatexnovaconfig.json', as_json([
    setting('Language', 'Language of the first universe', 'GameLanguage', 'en', 'enum', LANGUAGES),
    setting(VARIABLES[2][0], VARIABLES[2][1], 'TimeZone', 'UTC'),
    setting('Version', 'Release of the game: latest or a number such as 2.0.4. Press Update afterwards, all data stays.', 'GameVersion', 'latest',
            category='Updates', sub='Server Updates:build:-1')]))
write('amp/ultimatexnova.kvp', f'''Meta.DisplayName={NAME}
Meta.Description={TEXT}
Meta.OS=Linux
Meta.AarchSupport=Native
Meta.Arch=All
Meta.Author={NAME}
Meta.URL=https://ultimatexnova.de/
Meta.DisplayImageSource=url:{REPO}/icon.png
Meta.EndpointURIFormat={{ip}}:{{GenericModule.App.Ports.$ServerPort}}
Meta.ConfigManifest=ultimatexnovaconfig.json
Meta.MetaConfigManifest=ultimatexnovametaconfig.json
Meta.ConfigRoot=ultimatexnova.kvp
Meta.MinAMPVersion=2.6.2.6
Meta.SpecificDockerImage=ghcr.io/ultimatexnova/server:amp
Meta.DockerRequired=True
Meta.DockerBaseReadOnly=False
Meta.ContainerPolicy=Required
Meta.ContainerPolicyReason=PHP, web server and database are part of the container.
Meta.ExtraSetupStepsURI=
Meta.Prerequsites=[]
Meta.ExtraContainerPackages=[]
Meta.ConfigReleaseState=NotSpecified
Meta.NoCommercialUsage=False
Meta.ConfigVersion=1
Meta.ReleaseNotes=
Meta.BreakingReleaseNotes=
Meta.AppConfigId={uuid.uuid5(uuid.NAMESPACE_URL, 'https://github.com/ultimateXnova/server#amp-app')}
Meta.ImportableExtensions=[]
Meta.AppIsMultiIPAware=True
App.DisplayName={NAME}
App.RootDir=./ultimatexnova/
App.BaseDirectory=./ultimatexnova/
App.ExecutableLinux=/bin/bash
App.WorkingDir=
App.LinuxCommandLineArgs=
App.CommandLineArgs=/usr/local/bin/uxn-start --port {{{{$ServerPort}}}} --ip {{{{$ApplicationIPBinding}}}} --data "{{{{$FullBaseDir}}}}"
App.UseLinuxIOREDIR=False
App.AppSettings={{}}
App.EnvironmentVariables={{"GAME_LANGUAGE":"{{{{GameLanguage}}}}","GAME_TIMEZONE":"{{{{TimeZone}}}}","GAME_VERSION":"{{{{GameVersion}}}}"}}
App.CommandLineParameterFormat=--{{0}} {{1}}
App.CommandLineParameterDelimiter= 
App.ExitMethod=OS_CLOSE
App.ExitTimeout=60
App.ExitString=stop
App.ExitFile=app_exit.lck
App.HasWriteableConsole=True
App.HasReadableConsole=True
App.UDPLogger=False
App.SupportsLiveSettingsChanges=False
App.ForceIPBinding=False
App.SupportsIPv6=False
App.ApplicationIPBinding=0.0.0.0
App.Ports=@IncludeJson[ultimatexnovaports.json]
App.AdminPortRef=0
App.PrimaryApplicationPortRef=ServerPort
App.UniversalSleepApplicationUDPPortRef=0
App.UniversalSleepSteamQueryPortRef=0
App.MaxUsers=0
App.UseRandomAdminPassword=False
App.PersistRandomPassword=False
App.RemoteAdminPassword=
App.AdminMethod=STDIO
App.AdminLoginTransform=None
App.UpdateSources=@IncludeJson[ultimatexnovaupdates.json]
App.PreStartStages=[]
App.UserActions=[]
App.ForceUpdate=False
App.ForceUpdateReason=
App.Compatibility=None
App.RapidStartup=False
App.SupportsUniversalSleep=False
App.ApplicationReadyMode=RegexMatch
Console.FilterMatchRegex=
Console.FilterMatchReplacement=
Console.ThrowawayMessageRegex=
Console.AppReadyRegex=^\\[ultimateXnova\\] {READY} on port \\d+$
Console.UserJoinRegex=^$
Console.UserLeaveRegex=^$
Console.UserChatRegex=^$
Console.UpdateAvailableRegex=^$
Console.MetricsRegex=
Console.SuppressLogAtStart=False
Console.ActivateLogRegex=
Console.UserActions={{}}
Limits.SleepMode=False
Limits.SleepOnStart=False
Limits.SleepDelayMinutes=5
Limits.DozeDelay=2
Limits.AutoRetryCount=2
Limits.SleepStartThresholdSeconds=25
''')
