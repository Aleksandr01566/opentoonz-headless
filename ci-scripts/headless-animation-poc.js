// Headless OpenToonz proof of concept: colored vector character, inbetweens, and scene render.
print("POC_STAGE palette");
var palette = new Palette();
var ink = palette.addColor(35, 35, 42, 255);
var skin = palette.addColor(255, 202, 166, 255);
var hoodie = palette.addColor(245, 190, 35, 255);
var shorts = palette.addColor(55, 105, 155, 255);
var shoe = palette.addColor(40, 170, 95, 255);
var bg = palette.addColor(190, 220, 238, 255);

function addStroke(vi, points, style, width) {
    var s = new Stroke();
    var pts = [];
    for (var i = 0; i < points.length; i++) pts.push([points[i][0], points[i][1], width]);
    s.addPoints(pts);
    s.build();
    s.setStyle(style);
    vi.addStroke(s);
}
function makeWalkPose(step) {
    var vi = new VectorImage();
    // Same drawing structure in both keys so OpenToonz can interpolate the strokes.
    vi.addFilledEllipse(0, 62, 27, 31, 2, ink, skin, 24);
    vi.addFilledEllipse(0, -4, 25, 43, 2, ink, hoodie, 24);
    vi.addFilledRect(-22, -42, 22, -19, 2, ink, shorts);
    addStroke(vi, [[-19, 14], [-34, -2], [-28 + step * 0.35, -22]], ink, 5);
    addStroke(vi, [[19, 14], [34, -2], [28 - step * 0.35, -22]], ink, 5);
    addStroke(vi, [[-10, -39], [-17 - step * 0.5, -63], [-25 - step, -82 + step]], ink, 7);
    addStroke(vi, [[10, -39], [17 + step * 0.5, -63], [25 + step, -82 - step]], ink, 7);
    addStroke(vi, [[-25 - step, -82 + step], [-14 - step, -84 + step], [-7 - step, -82 + step]], shoe, 7);
    addStroke(vi, [[25 + step, -82 - step], [36 + step, -84 - step], [43 + step, -82 - step]], shoe, 7);
    // Simple face details, retained in both keys.
    addStroke(vi, [[-10, 68], [-8, 70], [-6, 68]], ink, 2);
    addStroke(vi, [[6, 68], [8, 70], [10, 68]], ink, 2);
    addStroke(vi, [[-6, 52], [0, 49], [6, 52]], ink, 2);
    vi.setPalette(palette);
    return vi;
}
print("POC_STAGE key drawings");
var poseA = makeWalkPose(-9);
var poseB = makeWalkPose(9);
print("POC_STAGE inbetween");
var inbetween = new Inbetween(poseA.toImage(), poseB.toImage());

print("POC_STAGE scene");
var scene = new Scene();
scene.setCameraSize(640, 360);
scene.setFrameRate(12);
var bgLevel = scene.newLevel("Vector", "poc_background");
var bgImage = new VectorImage();
bgImage.addFilledRect(-320, -180, 320, 180, 0, bg, bg);
bgImage.setPalette(palette);
bgLevel.setFrame(1, bgImage.toImage());

var charLevel = scene.newLevel("Vector", "poc_character");
charLevel.setFrame(1, poseA.toImage());
for (var f = 0; f < 7; f++) {
    scene.setCell(f, 0, bgLevel, 1);
    var t = f / 6.0;
    var drawing = (f === 0) ? poseA.toImage() : (f === 6) ? poseB.toImage() : inbetween.tween(t, "easeInOut");
    charLevel.setFrame(f + 1, drawing);
    scene.setCell(f, 1, charLevel, f + 1);
}
print("POC_STAGE renderer");
var renderer = new Renderer();
renderer.threadCount = 1;
for (var frame = 0; frame < 7; frame++) {
    print("POC_STAGE render_frame", frame + 1);
    var rendered = renderer.renderFrame(scene, frame);
    if (!rendered || rendered.type !== "Raster") throw new Error("Renderer did not return a raster image for frame " + (frame + 1));
    rendered.save("/tmp/opentoonz-poc/frame_" + ("000" + (frame + 1)).slice(-4) + ".png");
}
print("POC_OK frames=7 resolution=640x360 colored_vector=inbetween scene_renderer=ok");
