_:

{
  programs.git = {
    enable = true;

    settings = {
      user = {
        name = "Red Dog of the Hills";
        email = "230697980+red-dog-of-the-hills@users.noreply.github.com";
      };

      init.defaultBranch = "main";
      pull.rebase = true;
      rebase.autostash = true;
      fetch.prune = true;
      core.autocrlf = "input";
      core.pager = "cat";
      color.ui = "auto";
      diff.colormoved = "zebra";
      merge.conflictstyle = "zdiff3";
    };
  };
}
