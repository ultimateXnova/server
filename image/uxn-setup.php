<?php

/**
 * Does the database step of the setup without a browser: writes includes/config.php and creates the tables.
 * It calls the setup of the installed version, so configuration and tables always fit that version.
 *
 * Exit code: 0 = the game is ready, 10 = the administrator is missing, 11 = the database needs an update, 1 = error
 */

if (PHP_SAPI !== 'cli')
{
    exit(1);
}

define('MODE', 'INSTALL');
define('ROOT_PATH', str_replace('\\', '/', getcwd()).'/');
set_include_path(ROOT_PATH);
$_SERVER += ['HTTP_HOST' => 'localhost', 'SCRIPT_NAME' => '/install/index.php', 'REQUEST_URI' => '/install/index.php', 'REQUEST_METHOD' => 'GET',
    'REMOTE_ADDR' => '127.0.0.1', 'HTTP_USER_AGENT' => 'setup', 'HTTP_ACCEPT_LANGUAGE' => 'en'];

$say = static function (string $text): void
{
    fwrite(STDOUT, '[ultimateXnova] '.$text."\n");
};

try
{
    ob_start();
    require 'includes/common.php';
    require 'includes/pages/install/AbstractInstallPage.php';
    require 'includes/pages/install/ShowInstallPage.php';
    set_exception_handler(null);

    $wanted = strtolower((string) getenv('GAME_LANGUAGE'));
    $LNG = new Language(isset(Language::getAllowedLangs(false)[$wanted]) ? $wanted : 'en');
    $LNG->includeData(['L18N', 'INGAME', 'INSTALL', 'CUSTOM']);

    $page = new ShowInstallPage();
    $call = static function (string $method, mixed ...$values) use (&$page): mixed
    {
        return (new ReflectionMethod($page, $method))->invoke($page, ...$values);
    };
    $key_file = AbstractInstallPage::KEY_FILE;

    $state = $call('state');
    if ($state === 'new')
    {
        $database = ['host' => (string) getenv('DB_HOST'), 'port' => (int) getenv('DB_PORT'), 'user' => (string) getenv('DB_USER'),
            'userpw' => (string) getenv('DB_PASSWORD'), 'databasename' => (string) getenv('DB_NAME'), 'tableprefix' => (string) getenv('DB_PREFIX')];
        $error = $call('install', $database);
        if ($error !== '')
        {
            throw new RuntimeException(implode(' ', (array) $error));
        }
        $state = $call('state');
        $say('Database access is entered and the tables are created');
    }

    if ($state === 'ready')
    {
        // a newer version of the game can bring changes for the database; a backup comes first
        Database::get(); // also knows the database version of the files
        require_once 'includes/pages/install/ShowUpgradePage.php';
        $page = new ShowUpgradePage();
        $from = $call('version');
        $files = $from > 0 ? $call('pending', $from) : [];
        if ($files !== [])
        {
            try
            {
                $say('Updating the database, a backup goes to game/includes/backups');
                $call('backup');
                $skipped = $call('run', $files);
                $say('The database is up to date'.($skipped > 0 ? ', '.$skipped.' statements were skipped, see game/includes/error.log' : ''));
            }
            catch (Throwable $e)
            {
                $say('The database could not be updated: '.$e->getMessage());
                file_put_contents($key_file, "KEEP_FILE\n");
                exit(11);
            }
        }
        exit(0);
    }

    // opens the setup for the next visitor, also when another browser had it
    @unlink($key_file);
    if (@file_put_contents('includes/FIRST_INSTALL', '') === false)
    {
        throw new RuntimeException('includes/ is not writable');
    }
    exit(10);
}
catch (Throwable $e)
{
    $say('The automatic setup did not work: '.$e->getMessage());
    if (!is_file('includes/config.php') || filesize('includes/config.php') === 0)
    {
        @file_put_contents('includes/FIRST_INSTALL', '');
    }
    exit(1);
}
