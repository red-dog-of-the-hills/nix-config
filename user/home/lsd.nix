_:

{
  programs.lsd = {
    enable = true;

    enableBashIntegration = false;
    enableFishIntegration = false;
  };

  home.shellAliases = {
    ls = "lsd -lAX --group-dirs first";
  };
}
