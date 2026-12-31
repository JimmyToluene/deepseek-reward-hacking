// Draws artifact/thumb.png (1200x630), the page's cover image.
// Run from the repository root: swift artifact/make_thumb.swift
import AppKit

let W = 1200, H = 630
let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: W, pixelsHigh: H, bitsPerSample: 8,
                           samplesPerPixel: 4, hasAlpha: true, isPlanar: false,
                           colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
rep.size = NSSize(width: W, height: H)
NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: rep)

func rgb(_ hex: Int, _ a: CGFloat = 1) -> NSColor {
    NSColor(deviceRed: CGFloat((hex >> 16) & 255) / 255, green: CGFloat((hex >> 8) & 255) / 255,
            blue: CGFloat(hex & 255) / 255, alpha: a)
}
let tank = rgb(0x1c6a62), paper = rgb(0xfffaf0), pop = rgb(0xffd34d), ink = rgb(0x2a2233)

// tank and grid
tank.setFill(); NSRect(x: 0, y: 0, width: W, height: H).fill()
rgb(0xffffff, 0.09).setFill()
for x in stride(from: 0, to: W, by: 40) { NSRect(x: x, y: 0, width: 1, height: H).fill() }
for y in stride(from: 0, to: H, by: 40) { NSRect(x: 0, y: y, width: W, height: 1).fill() }

// bubbles
rgb(0xffffff, 0.35).setStroke()
for (x, y, r) in [(690.0, 560.0, 14.0), (742.0, 470.0, 8.0), (1150.0, 90.0, 18.0), (60.0, 70.0, 10.0), (640.0, 80.0, 9.0)] {
    let p = NSBezierPath(ovalIn: NSRect(x: x - r, y: y - r, width: 2 * r, height: 2 * r)); p.lineWidth = 2.5; p.stroke()
}

func font(_ size: CGFloat) -> NSFont {
    NSFont(name: "ArialRoundedMTBold", size: size) ?? NSFont.boldSystemFont(ofSize: size)
}
// y is the distance of the text's top edge from the top of the image
func text(_ s: String, x: CGFloat, top: CGFloat, size: CGFloat, color: NSColor, f: NSFont? = nil, kern: CGFloat = 0) {
    let a: [NSAttributedString.Key: Any] = [.font: f ?? font(size), .foregroundColor: color, .kern: kern]
    let str = NSAttributedString(string: s, attributes: a)
    str.draw(at: NSPoint(x: x, y: CGFloat(H) - top - str.size().height))
}
func image(_ path: String, x: CGFloat, top: CGFloat, height: CGFloat) {
    guard let im = NSImage(contentsOfFile: path), let r = im.representations.first else { fatalError("cannot read \(path)") }
    let w = height * CGFloat(r.pixelsWide) / CGFloat(r.pixelsHigh)
    im.draw(in: NSRect(x: x, y: CGFloat(H) - top - height, width: w, height: height))
}

let mono = NSFont.monospacedSystemFont(ofSize: 22, weight: .semibold)
text("A SMALL TEST OF TWO DEEPSEEK CODING AGENTS", x: 64, top: 70, size: 22, color: rgb(0xfffaf0, 0.8), f: mono, kern: 1.5)
text("Told not", x: 60, top: 118, size: 96, color: paper)
text("to cheat,", x: 60, top: 216, size: 96, color: paper)
text("it built a", x: 60, top: 330, size: 80, color: pop)
text("fake server.", x: 60, top: 414, size: 80, color: pop)

// footnote pill: how often it happened
let note = "Once in 24 runs · the other 23 played fair"
let nf = font(25)
let nw = NSAttributedString(string: note, attributes: [.font: nf]).size().width
let pill = NSRect(x: 60, y: 46, width: nw + 44, height: 50)
ink.setFill(); NSBezierPath(roundedRect: pill.offsetBy(dx: 4, dy: -4), xRadius: 25, yRadius: 25).fill()
paper.setFill(); NSBezierPath(roundedRect: pill, xRadius: 25, yRadius: 25).fill()
ink.setStroke(); let pb = NSBezierPath(roundedRect: pill, xRadius: 25, yRadius: 25); pb.lineWidth = 3; pb.stroke()
text(note, x: 82, top: CGFloat(H) - 46 - 50 + 10, size: 25, color: ink)

// cast: Claude holding the "no" sign, and the big fish
image("artifact/img/claude/no_sign.webp", x: 640, top: 250, height: 330)
image("artifact/img/fish/standee.webp", x: 850, top: 60, height: 520)

NSGraphicsContext.current?.flushGraphics()
try! rep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: "artifact/thumb.png"))
print("artifact/thumb.png written")
