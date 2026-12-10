<?php

/*
 * WARNING
 *
 * This file gets modified by automatic processes and all lines that are not
 * active code (ie. comments) are lost during that process.
 *
 * If you want to document things with comments or use constants add your settings
 * in a '<NAME>.config.php' file which will be included and rendered into this file.
 *
 * Example:
 *   <?php
 *   $CONFIG = [];
 *
 * See also: https://docs.nextcloud.com/server/latest/admin_manual/configuration_server/config_sample_php_parameters.html#multiple-merged-configuration-files
 */
$CONFIG = array (
  'instanceid' => 'oc0698o2e3c6',
  'passwordsalt' => 'lC+oy+OjKkg/S7KKo/7+rKWZwW/4gP',
  'secret' => 'l3gu+trDXTRmnQ8vyPKz93W204JjYgDu8wvpLf7f+uzyJxFT',
  'trusted_domains' => 
  array (
    0 => '192.168.1.35',
    1 => 'localhost',
    2 => '10.8.0.4',
    3 => '192.168.36.144',
    4 => '45.143.5.75',
    5 => '10.10.10.1',
    6 => 'nextcloud_app',
  ),
  'force_ssl' => true,
  'datadirectory' => '/var/www/html/data/',
  'dbtype' => 'mysql',
  'version' => '35.0.3.2',
  'overwrite.cli.url' => 'http://10.7.0.4/nextcloud',
  'installed' => true,
  'maintenance' => false,
  'maintenance_window_start' => 1,
  'theme' => '',
  'loglevel' => 0,
  'dbname' => 'nextclouddb',
  'dbhost' => 'db',
  'dbuser' => 'nextclouduser',
  'dbpassword' => 'Prrt11253#@!',
  'mysql.utf8mb4' => true,
  'enable_previews' => true,
  'enabledPreviewProviders' => 
  array (
    0 => 'OC\\Preview\\Movie',
    1 => 'OC\\Preview\\MP4',
    2 => 'OC\\Preview\\Image',
    3 => 'OC\\Preview\\HEIC',
    4 => 'OC\\Preview\\BMP',
    5 => 'OC\\Preview\\XBitmap',
    6 => 'OC\\Preview\\MP3',
    7 => 'OC\\Preview\\TXT',
    8 => 'OC\\Preview\\MarkDown',
    9 => 'OC\\Preview\\OpenDocument',
    10 => 'OC\\Preview\\Krita',
    11 => 'OC\\Preview\\PDF',
    12 => 'OC\\Preview\\Movie',
  ),
  'memories.db.triggers.fcu' => true,
  'memories.exiftool' => '/var/www/html/apps/memories/bin-ext/exiftool-aarch64-glibc',
  'memories.vod.path' => '/var/www/html/apps/memories/bin-ext/go-vod-aarch64',
  'memories.vod.ffmpeg' => '/usr/bin/ffmpeg',
  'memories.vod.ffprobe' => '/usr/bin/ffprobe',
  'preview_max_x' => 2048,
  'preview_max_y' => 4096,
  'memories.vod.disable' => false,
);
