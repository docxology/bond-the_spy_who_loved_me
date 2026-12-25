% LaTeX preamble for the LIPARUS manuscript.
%
% This file is passed to Pandoc with --include-in-header=preamble.md by the
% render command in docs/manuscript/README.md. It is raw LaTeX, not Markdown.

% Core mathematics
\usepackage{amsmath}
\usepackage{amssymb}
\usepackage{amsfonts}
\usepackage{amsthm}

% Document layout
\usepackage{geometry}
\geometry{margin=0.25in}
\usepackage{float}
\usepackage{graphicx}

% Tables
\usepackage{booktabs}
\usepackage{longtable}
\usepackage{array}

% Algorithm typesetting (for pseudocode in §2 Methodology)
\IfFileExists{algorithm2e.sty}{\usepackage[ruled,vlined,linesnumbered]{algorithm2e}}{}

% Code listings
\usepackage{listings}

% Typography and formatting
\usepackage{microtype}
\usepackage{xcolor}
\IfFileExists{siunitx.sty}{\usepackage[binary-units]{siunitx}}{}

% Cross-references and citations. Citations are rendered by Pandoc's
% citeproc, so no BibTeX/natbib package is loaded here.
\usepackage{hyperref}
\hypersetup{
    colorlinks=true,
    allcolors=red
}
\usepackage[capitalise,noabbrev]{cleveref}

% Unicode-capable mono font for code listings. Use JuliaMono when the TeX
% installation provides it and fall back to Latin Modern Mono otherwise, so
% the documented render command works on both macOS and Linux runners.
\usepackage{fontspec}
\IfFontExistsTF{JuliaMono-Regular}{%
  \setmonofont{JuliaMono-Regular}[Scale=MatchLowercase]
}{%
  \setmonofont{Latin Modern Mono}[Scale=MatchLowercase]
}

% Math font for unicode-math: Latin Modern Math has full BMP coverage,
% including the Greek and mathematical symbols used in the equations.
\setmathfont{latinmodern-math.otf}
