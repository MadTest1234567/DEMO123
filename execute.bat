@echo off
setlocal enabledelayedexpansion

rem Usage:
rem   execute.bat [--env ENVIRONMENT] [--marker MARKER] [--execution_id EXECUTION_ID] [--dry-run] [--filenames FILENAMES] [--concurrent JOBS] [pytest args...]

set "TEST_ENVIRONMENT=default"
set "EXECUTION_ID="
set "DRY_RUN=false"
set "FILENAMES="
set "ARGS="
set "CONCURRENT_JOBS=1"

echo Starting test execution script...

:parse_args
if "%~1"=="" goto after_parse
if "%~1"=="--env" (
  set "TEST_ENVIRONMENT=%~2"
  shift
  shift
  goto parse_args
)
if "%~1"=="--marker" (
  set "MARKER=%~2"
  shift
  shift
  goto parse_args
)
if "%~1"=="--execution_id" (
  set "EXECUTION_ID=%~2"
  shift
  shift
  goto parse_args
)
if "%~1"=="--dry-run" (
  set "DRY_RUN=true"
  shift
  goto parse_args
)
if "%~1"=="--filenames" (
  shift
  :parse_filenames
  if "%~1"=="" goto after_parse
  if "%~1:~0,2%"=="--" goto after_parse
  if "!FILENAMES!"=="" (
    set "FILENAMES=tests\testList\%~1"
  ) else (
    set "FILENAMES=!FILENAMES! tests\testList\%~1"
  )
  shift
  goto parse_filenames
)
if "%~1"=="--concurrent" (
  set "CONCURRENT_JOBS=%~2"
  shift
  shift
  goto parse_args
)
rem Collect all other arguments
if "!ARGS!"=="" (
  set "ARGS=%~1"
) else (
  set "ARGS=!ARGS! %~1"
)
shift
goto parse_args

:after_parse

if "%DRY_RUN%"=="true" (
  echo [DRY RUN] Collecting tests without execution...
  echo Command: pytest --collect-only
  pytest --collect-only
  goto end
)

if "%EXECUTION_ID%"=="" (
  for /f %%i in ('powershell -NoProfile -Command "Get-Date -Format yyyyMMdd_HHmmss"') do set "EXECUTION_ID=%%i"
  set "EXECUTION_ID=!EXECUTION_ID!_%RANDOM%"
  echo No execution ID provided. Generated EXECUTION_ID: !EXECUTION_ID!
) else (
  echo Using provided EXECUTION_ID: %EXECUTION_ID%
)

set "RESULTS_DIR=output\%EXECUTION_ID%\results"
set "REPORT_DIR=output\%EXECUTION_ID%\report"

echo Creating results directory at: %RESULTS_DIR%
if not exist "%RESULTS_DIR%" mkdir "%RESULTS_DIR%"

rem Function to run tests sequentially
if %CONCURRENT_JOBS% LEQ 1 goto run_sequential

rem Concurrent execution
echo Executing tests with %CONCURRENT_JOBS% concurrent jobs and environment: %TEST_ENVIRONMENT%
echo Execution ID: %EXECUTION_ID%
echo Process ID: %RANDOM%
echo Mode: Parallel execution (%CONCURRENT_JOBS% jobs)

rem Get test files for distribution
set "TEST_FILES_LIST="
if defined FILENAMES (
  set "TEST_FILES_LIST=%FILENAMES%"
) else (
  rem Find test files in default directory
  for /f "delims=" %%f in ('dir /b /s "tests\testList\*.py" 2^>nul') do (
    if "!TEST_FILES_LIST!"=="" (
      set "TEST_FILES_LIST=%%f"
    ) else (
      set "TEST_FILES_LIST=!TEST_FILES_LIST! %%f"
    )
  )
)

if "!TEST_FILES_LIST!"=="" (
  echo No test files found. Exiting.
  goto end
)

rem Count test files
set "FILE_COUNT=0"
for %%f in (!TEST_FILES_LIST!) do (
  set /a FILE_COUNT+=1
)

echo Distributing %FILE_COUNT% test files across %CONCURRENT_JOBS% jobs

rem Calculate files per job
set /a FILES_PER_JOB=%FILE_COUNT%/%CONCURRENT_JOBS%
if %FILES_PER_JOB% EQU 0 set FILES_PER_JOB=1

rem Start concurrent jobs
set "JOB_PIDS="
for /l %%i in (0,1,%CONCURRENT_JOBS%) do (
  if %%i LSS %CONCURRENT_JOBS% (
    set "JOB_RESULTS_DIR=%RESULTS_DIR%\job_%%i"
    if not exist "!JOB_RESULTS_DIR!" mkdir "!JOB_RESULTS_DIR!"
    
    rem Calculate file range for this job
    set /a START_IDX=%%i*%FILES_PER_JOB%
    set /a END_IDX=!START_IDX!+%FILES_PER_JOB%
    
    rem Get files for this job
    set "JOB_FILES="
    set "CURRENT_IDX=0"
    for %%f in (!TEST_FILES_LIST!) do (
      if !CURRENT_IDX! GEQ !START_IDX! if !CURRENT_IDX! LSS !END_IDX! (
        if "!JOB_FILES!"=="" (
          set "JOB_FILES=%%f"
        ) else (
          set "JOB_FILES=!JOB_FILES! %%f"
        )
      )
      set /a CURRENT_IDX+=1
    )
    
    echo [Job %%i] Starting with files: !JOB_FILES!
    
    rem Build command for this job
    set "JOB_CMD=pytest"
    if defined MARKER set "JOB_CMD=!JOB_CMD! -m %MARKER%"
    set "JOB_CMD=!JOB_CMD! --alluredir !JOB_RESULTS_DIR!"
    if defined JOB_FILES set "JOB_CMD=!JOB_CMD! !JOB_FILES!"
    if defined ARGS set "JOB_CMD=!JOB_CMD! %ARGS%"
    
    echo [Job %%i] Command: !JOB_CMD!
    
    rem Start job in background
    start /b "Job_%%i" cmd /c "!JOB_CMD! ^& echo Job %%i completed ^> %RESULTS_DIR%\job_%%i_status.txt"
    
    rem Small delay to prevent resource conflicts
    timeout /t 2 /nobreak >nul
  )
)

rem Wait for all jobs to complete
echo Waiting for all %CONCURRENT_JOBS% jobs to complete...
:wait_jobs
set "COMPLETED_JOBS=0"
for /l %%i in (0,1,%CONCURRENT_JOBS%) do (
  if %%i LSS %CONCURRENT_JOBS% (
    if exist "%RESULTS_DIR%\job_%%i_status.txt" (
      set /a COMPLETED_JOBS+=1
    )
  )
)
if %COMPLETED_JOBS% LSS %CONCURRENT_JOBS% (
  timeout /t 5 /nobreak >nul
  goto wait_jobs
)

echo All %CONCURRENT_JOBS% jobs completed.

rem Merge results from all jobs
echo Merging results from %CONCURRENT_JOBS% parallel jobs...
for /l %%i in (0,1,%CONCURRENT_JOBS%) do (
  if %%i LSS %CONCURRENT_JOBS% (
    set "JOB_DIR=%RESULTS_DIR%\job_%%i"
    echo Merging results from job_%%i
    if exist "!JOB_DIR!" (
      for /f "delims=" %%f in ('dir /b "!JOB_DIR!\*.*" 2^>nul') do (
        if not exist "%RESULTS_DIR%\%%f" (
          copy "!JOB_DIR!\%%f" "%RESULTS_DIR%\%%f" >nul
        ) else (
          copy "!JOB_DIR!\%%f" "%RESULTS_DIR%\job_%%i_%%f" >nul
        )
      )
    )
  )
)

rem Count merged files
set "JSON_COUNT=0"
set "ATTACHMENT_COUNT=0"
for /f %%f in ('dir /b "%RESULTS_DIR%\*.json" 2^>nul ^| find /c /v ""') do set "JSON_COUNT=%%f"
for /f %%f in ('dir /b "%RESULTS_DIR%\*.*" 2^>nul ^| find /c /v "" ^| findstr /v "json xml"') do set "ATTACHMENT_COUNT=%%f"

echo Merge completed: %JSON_COUNT% JSON files, %ATTACHMENT_COUNT% attachments

rem Clean up status files
for /l %%i in (0,1,%CONCURRENT_JOBS%) do (
  if %%i LSS %CONCURRENT_JOBS% (
    if exist "%RESULTS_DIR%\job_%%i_status.txt" del "%RESULTS_DIR%\job_%%i_status.txt"
  )
)

goto test_completed

:run_sequential
echo Executing tests with single job and environment: %TEST_ENVIRONMENT%
echo Execution ID: %EXECUTION_ID%
echo Process ID: %RANDOM%
echo Mode: Sequential execution

set "CMD=pytest"

if defined MARKER (
  echo Filtering tests with marker: %MARKER%
  set "CMD=!CMD! -m %MARKER%"
)

set "CMD=!CMD! --alluredir %RESULTS_DIR%"

if defined FILENAMES (
  echo Using provided filenames: %FILENAMES%
  set "CMD=!CMD! !FILENAMES!"
) else (
  echo No filenames provided. Using default test path from pytest.ini.
  set "CMD=!CMD! tests\testList"
)

if defined ARGS (
  echo Passing additional pytest arguments: %ARGS%
  set "CMD=!CMD! !ARGS!"
)

echo Running command: !CMD!
call !CMD!

:test_completed
echo Test execution completed.

echo Generating Allure report in: %REPORT_DIR%
call allure generate "%RESULTS_DIR%" --clean -o "%REPORT_DIR%"

rem Purge older output files and folders, keep only the current execution folder
if exist "%~dp0output\" (
  echo Purging old files and folders in '%~dp0output\', keeping only '!EXECUTION_ID!'...
  pushd "%~dp0output"
  
  rem Remove all directories except current execution
  for /f "delims=" %%D in ('dir "%~dp0output" /b /ad 2^>nul ^| findstr /vix "%EXECUTION_ID%"') do (
    rmdir /s /q "%~dp0output\%%D"
  )
  
  rem Remove all files (not directories)
  for /f "delims=" %%F in ('dir "%~dp0output" /b /a-d 2^>nul') do (
    del /q "%~dp0output\%%F"
  )
  
  popd
) else (
  echo No output folder found.
)

rem UNCOMMENTED FOR OPEN REPORT IN URL
rem echo Opening Allure report at: %REPORT_DIR%
rem allure open "%REPORT_DIR%"

:end
endlocal
