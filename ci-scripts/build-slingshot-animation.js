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
var renderer = new Renderer();
renderer.threadCount = 1;
for (var frame = 0; frame < 15; frame++) {
    var rendered = renderer.renderFrame(scene, frame);
    if (!rendered || rendered.type !== "Raster") {
        throw new Error("OpenToonz failed to render frame " + (frame + 1));
    }
    rendered.save("characters/hero/animations/slingshot/rendered/frame_" + ("0" + (frame + 1)).slice(-2) + ".png");
}
scene.save("characters/hero/animations/slingshot/slingshot_scene.tnz");
print("SLINGSHOT_OK frames=15 fps=12 xsheet=1col raster=rendered");
