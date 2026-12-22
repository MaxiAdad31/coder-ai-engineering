#!/usr/bin/env bash
#
# AI Engineering - SDD context activation (pre-entrega-02)
#
# Usage:   source ./activate-sdd.sh          (from any directory, Bash or Zsh)
#          source /path/to/pre-entrega-02/activate-sdd.sh
#
# What it does (Spec Kit 1.5.0):
#   - Resolves the SDD root as the directory that contains this script.
#   - Validates .specify/, the expected Git root (parent of the SDD root)
#     and the absence of nested Git repositories inside the SDD root.
#   - Clears inherited SDD variables (SPECIFY_FEATURE,
#     SPECIFY_FEATURE_DIRECTORY, SPECIFY_FEATURE_NO_PERSIST, SPECIFY_INIT_DIR).
#   - Exports SPECIFY_INIT_DIR=<SDD root>, which .specify/scripts/bash/common.sh
#     (get_repo_root) gives priority over cwd-based discovery.
#
# It does NOT select an active feature, change directory, touch Git state,
# write any file or change shell options. The environment is only changed
# if every check passes. Safe to source repeatedly.
#
# Errors: the script returns non-zero (it never calls `exit` when sourced),
# so an interactive shell stays open. If the calling shell has errexit
# enabled (`set -e`), a non-zero `source` terminates that caller like any
# other failing command. In that case guard the call:
#
#     if source ./activate-sdd.sh; then
#         : # SDD context active
#     else
#         echo "SDD activation failed" >&2
#     fi

# Refuse direct execution: exported variables would die with the child shell.
if [ -n "${ZSH_VERSION:-}" ]; then
    case "${ZSH_EVAL_CONTEXT:-}" in
        *:file*) ;;
        *) echo "ERROR: activate-sdd.sh must be sourced: source ./activate-sdd.sh" >&2; exit 1 ;;
    esac
elif [ -n "${BASH_VERSION:-}" ]; then
    if [ "${BASH_SOURCE[0]:-}" = "${0:-}" ]; then
        echo "ERROR: activate-sdd.sh must be sourced: source ./activate-sdd.sh" >&2
        exit 1
    fi
else
    echo "ERROR: activate-sdd.sh supports Bash and Zsh only." >&2
    return 1 2>/dev/null || exit 1
fi

__sdd_activate_main() {
    local script_path="${1:-}"
    local sdd_root expected_git_root git_root branch nested feature_info var

    if [ -z "$script_path" ]; then
        echo "ERROR: [sdd] cannot determine the script location." >&2
        return 1
    fi

    # Physical, absolute SDD root (subshell: the caller's cwd is untouched).
    sdd_root="$(CDPATH= cd -- "$(dirname -- "$script_path")" 2>/dev/null && pwd -P)" || {
        echo "ERROR: [sdd] cannot resolve the SDD root from: $script_path" >&2
        return 1
    }

    if [ ! -d "$sdd_root/.specify" ]; then
        echo "ERROR: [sdd] no .specify/ directory in $sdd_root" >&2
        return 1
    fi

    # Git overrides would change which repository git resolves.
    if [ -n "${GIT_DIR:-}" ] || [ -n "${GIT_WORK_TREE:-}" ]; then
        echo "ERROR: [sdd] GIT_DIR/GIT_WORK_TREE are set; unset them before activating." >&2
        return 1
    fi

    if ! command -v git >/dev/null 2>&1; then
        echo "ERROR: [sdd] git is not available in PATH." >&2
        return 1
    fi

    # Layout contract: one Git root, one SDD root per delivery directly below it.
    expected_git_root="$(CDPATH= cd -- "$sdd_root/.." 2>/dev/null && pwd -P)" || return 1

    if [ -e "$sdd_root/.git" ]; then
        echo "ERROR: [sdd] nested Git repository detected: $sdd_root/.git" >&2
        return 1
    fi

    git_root="$(git -C "$sdd_root" rev-parse --show-toplevel 2>/dev/null)" || {
        echo "ERROR: [sdd] $sdd_root is not inside a Git work tree." >&2
        return 1
    }
    git_root="$(CDPATH= cd -- "$git_root" 2>/dev/null && pwd -P)" || return 1

    if [ "$git_root" != "$expected_git_root" ]; then
        echo "ERROR: [sdd] unexpected Git root: $git_root (expected $expected_git_root)" >&2
        return 1
    fi

    # Any .git entry (directory, or file for worktrees/submodules) below the
    # SDD root breaks isolation. Environment and cache directories are pruned,
    # so find does not descend into them (BSD and GNU find compatible).
    nested="$(find "$sdd_root" -mindepth 1 \
        \( -type d \( -name .venv -o -name venv -o -name node_modules \
                     -o -name __pycache__ -o -name .pytest_cache -o -name .ruff_cache \) -prune \) \
        -o \( -name .git -print -prune \) 2>/dev/null | head -n 1)"
    if [ -n "$nested" ]; then
        echo "ERROR: [sdd] nested Git repository detected: $nested" >&2
        return 1
    fi

    branch="$(git -C "$git_root" branch --show-current 2>/dev/null)"
    [ -n "$branch" ] || branch="(detached HEAD)"

    # --- All checks passed: mutate the environment. ---
    for var in SPECIFY_FEATURE SPECIFY_FEATURE_DIRECTORY SPECIFY_FEATURE_NO_PERSIST \
               SPECIFY_INIT_DIR _SPECIFY_INVOKE_SEPARATOR_CACHE_REPO_ROOT \
               _SPECIFY_INVOKE_SEPARATOR_CACHE_VALUE; do
        unset "$var"
    done
    export SPECIFY_INIT_DIR="$sdd_root"

    if [ -f "$sdd_root/.specify/feature.json" ]; then
        feature_info="none pinned by env; .specify/feature.json present (Spec Kit fallback)"
    else
        feature_info="none (no SPECIFY_FEATURE*, no .specify/feature.json)"
    fi

    echo "SDD context activated"
    echo "  Git root:         $git_root"
    echo "  SDD root:         $SPECIFY_INIT_DIR"
    echo "  Git branch:       $branch"
    echo "  Active feature:   $feature_info"
    return 0
}

# The helper runs as an `if` condition so its internal checks are not cut
# short by a caller's errexit; its status is then returned unchanged (see the
# errexit note in the header). The helper and the status variable are removed.
if [ -n "${ZSH_VERSION:-}" ]; then
    if eval '__sdd_activate_main "${(%):-%x}"'; then __sdd_activate_rc=0; else __sdd_activate_rc=$?; fi
else
    if __sdd_activate_main "${BASH_SOURCE[0]}"; then __sdd_activate_rc=0; else __sdd_activate_rc=$?; fi
fi
eval "unset -f __sdd_activate_main; unset __sdd_activate_rc; return $__sdd_activate_rc"
