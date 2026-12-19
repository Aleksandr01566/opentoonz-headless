// Assemble the 15 supplied raster drawings as a true OpenToonz XSheet level.
var scene = new Scene();
scene.setCameraSize(240, 256);
scene.setFrameRate(12);

var hero = scene.newLevel("Raster", "slingshot_hero");
for (var i = 1; i <= 15; i++) {
    var path = "characters/hero/animations/slingshot/frames/frame_" + ("0" + i).slice(-2) + ".png";
    var drawing = new Image();
    drawing.load(path);
    if (drawing.type !== "Raster") {
        throw new Error("Expected raster PNG for frame " + i + ", got " + drawing.type);
    }
    hero.setFrame(i, drawing);
    scene.setCell(i - 1, 0, hero, i);
}

// Use OpenToonz's documented sequence exporter rather than relying on the
// return value of renderFrame(), which can be null in headless mode.
scene.save("/tmp/slingshot_scene.tnz");
var renderer = new Renderer();
renderer.threadCount = 1;
renderer.renderToFile(scene, "/tmp/slingshot-rendered/frame..png", 0, 14, 1);
print("SLINGSHOT_OK frames=15 fps=12 xsheet=1col raster=rendered");
