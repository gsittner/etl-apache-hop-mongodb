@echo off
title MongoDB 7.0 Local - PF Apache Hop
echo Verificando e iniciando servidor MongoDB 7.0 en 127.0.0.1:27017...
if not exist "%~dp0mongodb-data\db" mkdir "%~dp0mongodb-data\db"
"%~dp0mongodb-win\mongodb-win32-x86_64-windows-7.0.14\bin\mongod.exe" --dbpath "%~dp0mongodb-data\db" --bind_ip 127.0.0.1 --port 27017
