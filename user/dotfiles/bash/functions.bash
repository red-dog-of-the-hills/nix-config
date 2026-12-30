#
# ~/.bash_functions
#

# Create a file recursively
ptouch() {
    local file
    for file in "$@"; do
        mkdir -p "$(dirname "$file")" && touch "$file"
    done
}
