import {
  AmbientLight, Box3, Color, DirectionalLight, Group, PerspectiveCamera, Scene, Vector3, WebGLRenderer,
} from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";

export async function mountBook(canvas, url) {
  const gltf = await new GLTFLoader().loadAsync(url.href);
  const renderer = new WebGLRenderer({ canvas, antialias: true });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.5));
  const scene = new Scene();
  scene.background = new Color("#25332e");
  const camera = new PerspectiveCamera(40, 1, .01, 40);
  const light = new DirectionalLight("#fff1d4", 2.5);
  light.position.set(2, 4, 5);
  scene.add(light, new AmbientLight("#c5d7ff", 2.4));

  const model = gltf.scene;
  const bounds = new Box3().setFromObject(model);
  model.position.sub(bounds.getCenter(new Vector3()));
  const pivot = new Group();
  pivot.add(model);
  scene.add(pivot);

  const meshes = [];
  model.traverse(object => {
    if (!object.isMesh) return;
    object.material = object.material.clone();
    meshes.push(object);
  });

  function render() {
    if (!canvas.clientWidth || !canvas.clientHeight) return;
    renderer.setSize(canvas.clientWidth, canvas.clientHeight, false);
    camera.aspect = canvas.clientWidth / canvas.clientHeight;
    camera.position.set(-1.4, 2.7, Math.max(2.8, 3.0 / camera.aspect));
    camera.lookAt(0, 0, 0);
    camera.updateProjectionMatrix();
    renderer.render(scene, camera);
  }

  const observer = new ResizeObserver(render);
  observer.observe(canvas);
  render();

  return {
    resize: render,
    rotate(direction) {
      pivot.rotation.y += direction * Math.PI / 8;
      render();
    },
    highlight(area) {
      for (const mesh of meshes) {
        const highlighted = mesh.name.startsWith(area);
        mesh.material.emissive?.set(highlighted ? "#f1be62" : "#000000");
        mesh.material.emissiveIntensity = highlighted ? .73 : 0;
      }
      render();
    },
  };
}
