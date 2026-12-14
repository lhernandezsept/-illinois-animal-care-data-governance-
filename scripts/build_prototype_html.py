from pathlib import Path

def make_svg(bg, ear_svg, face_col, muzzle_svg, extra_svg=""):
    return (
        f'<svg viewBox="0 0 100 100" width="100%" height="100%">'
        f'<rect width="100" height="100" fill="{bg}"/>{ear_svg}'
        f'<circle cx="50" cy="53" r="27" fill="{face_col}"/>{muzzle_svg}'
        f'<circle cx="40" cy="47" r="4" fill="#1e293b"/>'
        f'<circle cx="60" cy="47" r="4" fill="#1e293b"/>{extra_svg}</svg>'
    )

avatars = {
    "PET-501": make_svg(
        "#dbeafe",
        '<ellipse cx="24" cy="54" rx="11" ry="21" fill="#7c2d12"/><ellipse cx="76" cy="54" rx="11" ry="21" fill="#7c2d12"/>',
        "#d97706",
        '<circle cx="50" cy="61" r="13" fill="#fef3c7"/><ellipse cx="50" cy="56" rx="5" ry="4" fill="#1e293b"/>'
    ),
    "PET-502": make_svg(
        "#fce7f3",
        '<circle cx="27" cy="38" r="14" fill="#eab308"/><circle cx="73" cy="38" r="14" fill="#eab308"/><circle cx="50" cy="29" r="15" fill="#fde047"/>',
        "#fef08a",
        '<ellipse cx="50" cy="58" rx="5" ry="4" fill="#1e293b"/>',
        '<circle cx="74" cy="24" r="6" fill="#ffffff"/>'
    ),
    "PET-503": make_svg(
        "#dcfce7",
        '<polygon points="22,40 16,66 32,60" fill="#92400e"/><polygon points="78,40 84,66 68,60" fill="#92400e"/>',
        "#b45309",
        '<ellipse cx="50" cy="61" rx="14" ry="11" fill="#f1f5f9"/><ellipse cx="50" cy="56" rx="5.5" ry="4" fill="#1e293b"/>'
    ),
    "PET-504": make_svg(
        "#fef3c7",
        '<polygon points="24,48 28,18 46,35" fill="#334155"/><polygon points="76,48 72,18 54,35" fill="#334155"/>',
        "#475569",
        '<polygon points="46,59 54,59 50,64" fill="#f472b6"/>',
        '<line x1="18" y1="58" x2="35" y2="60" stroke="#e2e8f0" stroke-width="2"/><line x1="65" y1="60" x2="82" y2="58" stroke="#e2e8f0" stroke-width="2"/>'
    ),
}

p = Path("prototype/pet_progress_prototype.html")
text = p.read_text(encoding="utf-8")
start = text.index("const AVATARS = {")
end = text.index("const ADDONS = [")

js_avatars = "const AVATARS = {\n" + "\n".join(f'  "{k}": \'{v}\',' for k, v in avatars.items()) + "\n};\n\n"
text = text[:start] + js_avatars + text[end:]
text = text.replace("let selectedStep = BOOKINGS.currentStep;", "let selectedStep = BOOKINGS[0].currentStep;")
text = text.replace("toLocaleTimeString(,", "toLocaleTimeString([],")
p.write_text(text, encoding="utf-8")
print("Successfully injected all 4 pet SVG avatars!")
