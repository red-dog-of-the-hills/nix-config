_:

{
  programs.helix = {
    enable = true;
    defaultEditor = true;

    settings = {
      theme = "rose_pine";

      editor.cursor-shape = {
        insert = "bar";
      };
    };
  };
}
