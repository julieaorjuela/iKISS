
    Welcome to iKISSS version: 1.2.0 ! 
    @author: Julie Orjuela (IRD)
    @email: julie.orjuela@ird.fr

    Licencied under MIT

_ikiss_completion() {
    local IFS=$'\n'
    local response

    response=$(env COMP_WORDS="${COMP_WORDS[*]}" COMP_CWORD=$COMP_CWORD _IKISS_COMPLETE=bash_complete $1)

    for completion in $response; do
        IFS=',' read type value <<< "$completion"

        if [[ $type == 'dir' ]]; then
            COMREPLY=()
            compopt -o dirnames
        elif [[ $type == 'file' ]]; then
            COMREPLY=()
            compopt -o default
        elif [[ $type == 'plain' ]]; then
            COMPREPLY+=($value)
        fi
    done

    return 0
}

_ikiss_completion_setup() {
    complete -o nosort -F _ikiss_completion ikiss
}

_ikiss_completion_setup;

