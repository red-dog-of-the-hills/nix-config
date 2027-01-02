_:

{
  programs.fzf = {
    enable = true;

    defaultCommand = "fd --type f --follow --hidden";

    fileWidget = {
      command = "fd --type f --follow --hidden";
      options = [ "--preview 'bat -n --color=always --line-range :200 {}'" ];
    };

    changeDirWidget = {
      command = "fd --type d --follow --hidden";
    };

    defaultOptions = [
      "--height 40%"
      "--layout=reverse"
      "--border"
    ];
  };
}
