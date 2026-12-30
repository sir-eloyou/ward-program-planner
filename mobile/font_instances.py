"""Create Android-compatible static faces from the original authorized variable font."""
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
base=Path('source-sans.ttf')
for weight,suffix in [(400,'regular'),(600,'semibold'),(700,'bold')]:
 out=base.with_name('source-sans-'+suffix+'.ttf')
 with TTFont(base) as variable:
  font=instantiateVariableFont(variable,{'wght':weight},inplace=False)
  assert 'fvar' not in font
  font.save(out)
 print(out, out.stat().st_size)

# The new paper faces are local static assets; official sources verified at build time.
import runpy
runpy.run_path(str(Path(__file__).resolve().parent/'extra-paper-fonts.py'))
