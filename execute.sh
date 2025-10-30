#!/bin/bash

# Usage:
# ./execute.sh [--env ENVIRONMENT] [--marker MARKER] [--execution_id EXECUTION_ID] [--dry-run] [--filenames FILENAMES] [--concurrent JOBS] [pytest args...]

TEST_ENVIRONMENT="default"
EXECUTION_ID=""
DRY_RUN=false
FILENAMES=()
ARGS=()
CONCURRENT_JOBS=1
echo "Starting test execution script..."

while [[ $# -gt 0 ]]; do
    case $1 in
        --env)
            TEST_ENVIRONMENT="$2"
            shift 2
            ;;
        --marker)
            MARKER="$2"
            shift 2
            ;;
        --execution_id)
            EXECUTION_ID="$2"
            shift 2
            ;;
        --dry-run)
            DRY_RUN=true
            shift
            ;;
        --filenames)
            shift  # Move to the next argument
            while [[ $# -gt 0 && ! $1 =~ ^-- ]]; do
                FILENAMES+=("tests/testList/$1")  # Append /tests/testList to each filename
                shift
            done
            ;;
        --concurrent)
            CONCURRENT_JOBS="$2"
            shift 2
            ;;
        *)
            ARGS+=("$1")  # Collect all other arguments
            shift
            ;;
    esac
done

if [[ "$DRY_RUN" == "true" ]]; then
    echo "[DRY RUN] Collecting tests without execution..."
    echo "Command: pytest --collect-only"
    pytest --collect-only
    exit 0
fi

export TEST_ENVIRONMENT

if [[ -z "$EXECUTION_ID" ]]; then
    EXECUTION_ID=$(date +"%Y%m%d_%H%M%S")_$$  # Add process ID for uniqueness
    echo "No execution ID provided. Generated EXECUTION_ID: $EXECUTION_ID"
else
    echo "Using provided EXECUTION_ID: $EXECUTION_ID"
fi

RESULTS_DIR="output/${EXECUTION_ID}/results"
REPORT_DIR="output/${EXECUTION_ID}/report"

echo "Creating results directory at: $RESULTS_DIR"
mkdir -p "$RESULTS_DIR"

# Function to get unique display number for this execution
get_unique_display() {
    local base_display=${1:-99}
    local display_num=$base_display
    
    # Check if display is in use by looking for X server processes
    while pgrep -f "Xvfb.*:$display_num" > /dev/null 2>&1; do
        ((display_num++))
    done
    
    echo $display_num
}

# Function to run tests sequentially
run_sequential() {
    local unique_display=$(get_unique_display)
    
    echo "Running tests sequentially on display :$unique_display"
    
    CMD="source ../.venv/bin/activate && xvfb-run -n $unique_display --server-args='-screen 0 1920x1080x24 -ac +extension GLX' pytest -v -s -log-cli-level=DEBUG"
    
    if [[ -n "$MARKER" ]]; then
        echo "Filtering tests with marker: $MARKER"
        CMD="$CMD -m $MARKER"
    fi
    
    CMD="$CMD --alluredir $RESULTS_DIR"
    
    # Use the provided filenames or default to the path in pytest.ini
    if [[ ${#FILENAMES[@]} -gt 0 ]]; then
        echo "Using provided filenames: ${FILENAMES[*]}"
        CMD="$CMD ${FILENAMES[*]}"
    else
        echo "No filenames provided. Using default test path from pytest.ini."
        CMD="$CMD tests/testList"  # Default path
    fi
    
    if [[ ${#ARGS[@]} -gt 0 ]]; then
        echo "Passing additional pytest arguments: ${ARGS[*]}"
        CMD="$CMD ${ARGS[*]}"
    fi
    
    echo "Running command: $CMD"
    eval $CMD
}

# Function to run tests in parallel
run_parallel() {
    echo "Running tests in parallel with $CONCURRENT_JOBS jobs"
    
    # Get test files to distribute
    local test_files=()
    if [[ ${#FILENAMES[@]} -gt 0 ]]; then
        test_files=("${FILENAMES[@]}")
    else
        # Find all test files in default directory
        mapfile -t test_files < <(find tests/testList -name "*.py" -type f | head -50)  # Limit for safety
    fi
    
    local total_files=${#test_files[@]}
    
    if [[ $total_files -eq 0 ]]; then
        echo "No test files found. Exiting."
        return 1
    fi
    
    echo "Distributing $total_files test files across $CONCURRENT_JOBS jobs"
    
    # Calculate files per job
    local files_per_job=$((total_files / CONCURRENT_JOBS))
    local remainder=$((total_files % CONCURRENT_JOBS))
    
    # Start parallel jobs
    local job_pids=()
    for ((i=0; i<CONCURRENT_JOBS; i++)); do
        local job_display=$(get_unique_display $((100 + i)))
        local job_results_dir="$RESULTS_DIR/job_$i"
        
        mkdir -p "$job_results_dir"
        
        # Calculate file range for this job
        local start_idx=$((i * files_per_job))
        local end_idx=$(((i + 1) * files_per_job))
        
        # Last job gets remaining files
        if [[ $i -eq $((CONCURRENT_JOBS - 1)) ]]; then
            end_idx=$((end_idx + remainder))
        fi
        
        # Get files for this job
        local job_files=("${test_files[@]:$start_idx:$((end_idx - start_idx))}")
        
        echo "[Job $i] Starting with ${#job_files[@]} files on display :$job_display"
        
        # Build command for this job
        local job_cmd="source ../.venv/bin/activate && xvfb-run -n $job_display --server-args='-screen 0 1920x1080x24 -ac +extension GLX' pytest -v -s --log-cli-level=DEBUG"
        
        if [[ -n "$MARKER" ]]; then
            job_cmd="$job_cmd -m $MARKER"
        fi
        
        job_cmd="$job_cmd --alluredir $job_results_dir"
        
        if [[ ${#job_files[@]} -gt 0 ]]; then
            job_cmd="$job_cmd ${job_files[*]}"
        fi
        
        if [[ ${#ARGS[@]} -gt 0 ]]; then
            job_cmd="$job_cmd ${ARGS[*]}"
        fi
        
        echo "[Job $i] Command: $job_cmd"
        
        # Run job in background
        (eval $job_cmd) &
        job_pids+=($!)
        
        # Small delay to prevent resource conflicts
        sleep 1
    done
    
    # Wait for all jobs to complete
    echo "Waiting for all $CONCURRENT_JOBS jobs to complete..."
    local failed_jobs=0
    
    for ((i=0; i<${#job_pids[@]}; i++)); do
        wait ${job_pids[$i]}
        local job_exit_code=$?
        
        if [[ $job_exit_code -ne 0 ]]; then
            echo "[Job $i] Failed with exit code: $job_exit_code"
            ((failed_jobs++))
        else
            echo "[Job $i] Completed successfully"
        fi
    done
    
    # Merge results from all jobs
    if [[ $CONCURRENT_JOBS -gt 1 ]]; then
        echo "Merging results from $CONCURRENT_JOBS parallel jobs..."
        
        # Function to merge job results with proper attachment handling
        merge_allure_results() {
            local job_counter=0
            
            for job_dir in "$RESULTS_DIR"/job_*; do
                if [[ -d "$job_dir" ]]; then
                    echo "Merging results from $(basename "$job_dir")"
                    
                    # Copy all files from job directory to main results directory
                    # This includes JSON files, XML files, and all attachments (screenshots, etc.)
                    find "$job_dir" -type f -name "*" | while read -r file; do
                        filename=$(basename "$file")
                        target_file="$RESULTS_DIR/$filename"
                        
                        # Handle potential filename conflicts by adding job prefix
                        if [[ -f "$target_file" ]]; then
                            # File exists, rename with job prefix
                            job_name=$(basename "$job_dir")
                            extension="${filename##*.}"
                            basename_no_ext="${filename%.*}"
                            target_file="$RESULTS_DIR/${job_name}_${basename_no_ext}.${extension}"
                        fi
                        
                        cp "$file" "$target_file"
                    done
                    
                    ((job_counter++))
                fi
            done
            
            echo "Successfully merged results from $job_counter job directories"
        }
        
        # Perform the merge
        merge_allure_results
        
        # Verify merge by counting files
        json_count=$(find "$RESULTS_DIR" -maxdepth 1 -name "*.json" | wc -l)
        attachment_count=$(find "$RESULTS_DIR" -maxdepth 1 -type f ! -name "*.json" ! -name "*.xml" | wc -l)
        
        echo "Merge completed: $json_count JSON files, $attachment_count attachments"
    fi
    
    if [[ $failed_jobs -gt 0 ]]; then
        echo "$failed_jobs out of $CONCURRENT_JOBS jobs failed"
        return 1
    fi
    
    return 0
}

# Cleanup function
cleanup() {
    echo "Cleaning up processes for execution: $EXECUTION_ID"
    jobs -p | xargs -r kill 2>/dev/null || true
    wait 2>/dev/null || true
}

# Set up cleanup trap
trap cleanup EXIT INT TERM

echo "Executing tests with environment: $TEST_ENVIRONMENT"
echo "Execution ID: $EXECUTION_ID"
echo "Process ID: $$"

# Execute tests based on concurrent jobs setting
if [[ $CONCURRENT_JOBS -gt 1 ]]; then
    echo "Mode: Parallel execution ($CONCURRENT_JOBS jobs)"
    run_parallel
else
    echo "Mode: Sequential execution"
    run_sequential
fi

echo "Test execution completed."

echo "Generating Allure report in: $REPORT_DIR"
allure generate "$RESULTS_DIR" --clean -o "$REPORT_DIR"

echo "Purging older output files and folders, keeping only the current execution folder"
if [[ -d "output" ]]; then
    # Remove all files and directories except the current execution folder
    find "output" -mindepth 1 -maxdepth 1 ! -name "$EXECUTION_ID" -exec rm -rf {} +
fi

# UNCOMMENTED FOR OPEN REPORT IN URL
# echo "Opening Allure report at: $REPORT_DIR"
# allure open "$REPORT_DIR"
