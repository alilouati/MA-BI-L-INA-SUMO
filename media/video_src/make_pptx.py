from pptx import Presentation
from pptx.util import Emu, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
import sys
REPO = "https://github.com/alilouati/MA-BI-L-INA-SUMO"
VID = REPO + "/blob/main/media/MA-BI-L-INA_video_abstract.mp4"
TITLE = "A multi-agent bi-level evolutionary optimized artificial immune network to control interrupted flow at signalized intersections"
p = Presentation(); p.slide_width, p.slide_height = Emu(12191695), Emu(6858000)
blank = p.slide_layouts[6]
def bar(s):
    r = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, p.slide_width, Emu(164592))
    r.fill.solid(); r.fill.fore_color.rgb = RGBColor(0x00, 0x3D, 0x91); r.line.fill.background()
def para(tf, text, size, bold, color, first=False, link=None):
    pa = tf.paragraphs[0] if first else tf.add_paragraph()
    r = pa.add_run(); r.text = text; r.font.size = Pt(size); r.font.bold = bold
    r.font.color.rgb = RGBColor.from_string(color); r.font.name = "Arial"
    if link: r.hyperlink.address = link
    return pa
def box(s, x, y, w, h):
    tf = s.shapes.add_textbox(Emu(x), Emu(y), Emu(w), Emu(h)).text_frame; tf.word_wrap = True; return tf
# 1
s = p.slides.add_slide(blank); bar(s); tf = box(s, 822960, 1188720, 10515600, 4572000)
para(tf, "Video abstract", 20, True, "2979D2", first=True)
para(tf, TITLE, 34, True, "1E232D"); para(tf, "", 10, False, "1E232D")
para(tf, "Ali Louati", 24, True, "003D91")
para(tf, "Department of Information Systems, College of Computer Engineering and Sciences, Prince Sattam bin Abdulaziz University, Al-Kharj 11942, Saudi Arabia", 16, False, "5A6473")
para(tf, "University of Tunis, Tunis, Tunisia", 16, False, "5A6473")
para(tf, "a.louati@psau.edu.sa", 16, False, "5A6473", link="mailto:a.louati@psau.edu.sa")
# 2
s = p.slides.add_slide(blank); bar(s)
para(box(s, 548640, 274320, 10972800, 548640), "Video abstract (113 s, click the video to play)", 20, True, "003D91", first=True)
s.shapes.add_movie(sys.argv[1], Emu(975207), Emu(868680), Emu(10241280), Emu(5760720), poster_frame_image=sys.argv[2], mime_type="video/mp4")
tf = box(s, 548640, 6400800, 10972800, 365760)
pa = para(tf, "If the video does not play: ", 12, False, "5A6473", first=True)
r = pa.add_run(); r.text = VID; r.font.size = Pt(12); r.font.color.rgb = RGBColor.from_string("2979D2"); r.hyperlink.address = VID
# 3
s = p.slides.add_slide(blank); bar(s); tf = box(s, 822960, 1371600, 10515600, 4572000)
para(tf, "Code, scenarios and all results", 28, True, "003D91", first=True)
para(tf, "github.com/alilouati/MA-BI-L-INA-SUMO", 26, True, "2979D2", link=REPO)
para(tf, "", 8, False, "1E232D")
pa = para(tf, "Video file: ", 16, False, "5A6473")
r = pa.add_run(); r.text = VID; r.font.size = Pt(16); r.font.color.rgb = RGBColor.from_string("2979D2"); r.hyperlink.address = VID
para(tf, "", 8, False, "1E232D")
para(tf, "Supported by Prince Sattam bin Abdulaziz University, project number PSAU/2027/R/1448", 16, False, "5A6473")
p.save(sys.argv[3])
