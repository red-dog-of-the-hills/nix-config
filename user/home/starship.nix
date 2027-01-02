_:

{
  programs.starship = {
    enable = true;

    settings = {
      add_newline = true;

      format = ''
        $username$hostname $directory $git_branch $python $rust
        $character'';

      username = {
        show_always = true;
        style_user = "bold purple";
        style_root = "bold red";
        format = "[$user]($style)@";
      };

      hostname = {
        ssh_only = false;
        style = "bold cyan";
        format = "[$hostname]($style)";
      };

      directory = {
        style = "bold blue";
        truncate_to_repo = false;
      };

      git_branch = {
        style = "bold green";
        format = "[$symbol$branch]($style)";
      };

      python = {
        style = "bold yellow";
        detect_extensions = [ ];
        detect_files = [ ];
        detect_folders = [ ];
        format = "[$symbol$version \\($virtualenv\\)]($style)";
      };

      rust = {
        style = "bold red";
        format = "[$symbol$version]($style)";
      };
    };
  };
}
