@echo off
title Ejecucion Consola Apache Hop ETL - wf_master_etl.hwf
cd /d "%~dp0hop-client\hop"
call hop-run.bat -j pf-hop-ecommerce -r local -f workflows/wf_master_etl.hwf
pause
