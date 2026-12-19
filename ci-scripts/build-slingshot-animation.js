// Assemble the 15 supplied raster drawings as a true OpenToonz XSheet level.
var scene = new Scene();
scene.setCameraSize(240, 256);
scene.setFrameRate(12);

var hero = scene.newLevel("Raster", "slingshot_hero");
for (var i = 1; i <= 15; i++) {
    var path = "characters/hero/animations/slingshot/frames/frame_" + ("0" + i).slice(-2) + ".png";
    var drawing = new Image();
    drawing.load(path);
    if (drawing.type !== "Raster" && drawing.type !== "ToonzRaster") {
        throw new Error("Expected raster PNG for frame " + i + ", got " + drawing.type);
    }
    hero.setFrame(i, drawing);
    scene.setCell(i - 1, 0, hero, i);
}

scene.save("/tmp/slingshot_scene.tnz");

// renderScene() is the documented synchronous API. renderToFile() is not
// exposed by this headless ScriptEngine build.
var renderer = new Renderer();
var rendered = renderer.renderScene(scene);
if (!rendered) {
    throw new Error("Renderer.renderScene() returned no level");
}
for (var frame = 0; frame < 15; frame++) {
    var image = rendered.getFrameByIndex(frame);
    if (!image) {
        throw new Error("Renderer produced no image for frame index " + frame);
    }
    var number = ("000" + (frame + 1)).slice(-4);
    image.save("/tmp/slingshot-rendered/frame." + number + ".png");
}
print("SLINGSHOT_OK frames=15 fps=12 xsheet=1col raster=rendered");
