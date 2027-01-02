_:

{
  programs.bat = {
    enable = true;
  };

  home = {
    sessionVariables = {
      BAT_PAGER = "";
      MANPAGER = "sh -c 'col -bx | bat --language=man --style=plain --paging=always'";
    };

    shellAliases = {
      cat = "bat";
    };
  };
}
