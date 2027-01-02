{ requiredEnv, ... }:

{
  programs.git = {
    enable = true;

    settings = {
      user = {
        name = requiredEnv "GIT_USER";
        email = requiredEnv "GIT_EMAIL";
      };

      core = {
        autocrlf = "input";
        pager = "cat";
      };

      init.defaultBranch = "main";
      pull.rebase = true;
      rebase.autostash = true;
      fetch.prune = true;
      color.ui = "auto";
      diff.colormoved = "zebra";
      merge.conflictstyle = "zdiff3";
    };
  };
}
