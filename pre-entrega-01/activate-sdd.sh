#!/usr/bin/env bash

# AI Engineering - SDD context activation
# Usage: source ./activate-sdd.sh
# Supported shells: Bash and Zsh

_sdd_activate() {
    local project_root

    project_root="$(pwd -P)" || return 1

    if [ ! -d "$project_root/.specify" ]; then
        echo "ERROR: Run this script from the SDD project root."
        return 1
    fi

    unset SPECIFY_FEATURE
    unset SPECIFY_FEATURE_DIRECTORY
    unset SPECIFY_FEATURE_NO_PERSIST

    export SPECIFY_INIT_DIR="$project_root"

    echo "SDD context activated"
    echo "Project root: $SPECIFY_INIT_DIR"
    echo "Git branch: $(git branch --show-current)"
}

_sdd_activate
