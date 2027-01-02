#
# ~/.config/fish/functions/ptouch.fish
#

# Create a file recursively
function ptouch
    for file in $argv
        mkdir -p (dirname "$file"); and touch "$file"
    end
end
