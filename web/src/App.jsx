import { useEffect, useRef, useState } from "react";
import logo from "./assets/logo.svg";

async function post(path, file, extra = {}) {
  const body = new FormData();
  body.append("file", file);
  Object.entries(extra).forEach(([k, v]) => body.append(k, v));
  const res = await fetch(`/api/${path}`, { method: "POST", body });
  if (!res.ok) throw new Error("La API no pudo procesar la imagen.");
  return res;
}

function Logo({ className }) {
  return <img className={className} src={logo} alt="Patli" />;
}

export default function App() {
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState("");
  const [results, setResults] = useState([]);
  const [selected, setSelected] = useState("");
  const [map, setMap] = useState("");
  const [status, setStatus] = useState("");
  const latest = useRef(0); // descarta respuestas de peticiones anteriores
  const [thresholds, setThresholds] = useState({});

  useEffect(() => () => { if (preview) URL.revokeObjectURL(preview); }, [preview]);
  useEffect(() => () => { if (map) URL.revokeObjectURL(map); }, [map]);

  async function explain(f, disease, id = ++latest.current) {
    setSelected(disease);
    setMap("");
    setStatus("Generando mapa…");
    try {
      const blob = await (await post("gradcam", f, { disease })).blob();
      if (id !== latest.current) return;
      setMap(URL.createObjectURL(blob));
      setStatus("");
    } catch (e) {
      if (id === latest.current) setStatus(e.message);
    }
  }

  async function analyze(f) {
    if (!f) return;
    const id = ++latest.current;
    setFile(f);
    setPreview(URL.createObjectURL(f));
    setResults([]);
    setMap("");
    setStatus("Analizando…");
    try {
     const { probabilidades, umbrales } = await (await post("predict", f)).json();
      if (id !== latest.current) return;
      setThresholds(umbrales);
      const ordered = Object.entries(probabilidades).sort((a, b) => b[1] - a[1]);
      setResults(ordered);
      await explain(f, ordered[0][0], id);
    } catch (e) {
      if (id === latest.current) setStatus(e.message);
    }
  }

  return (
    <>
      <header><a href="#inicio" aria-label="Inicio"><Logo className="mini" /></a><a href="#analizar">Analizar</a></header>
      <div className="hero" id="inicio">
        <h1><Logo className="big" /></h1>
        <p className="tagline">Predecir tu hoy para proteger tu mañana</p>
        <a className="cta" href="#analizar">Analizar radiografía</a>
        <svg className="wave" viewBox="0 0 600 130" preserveAspectRatio="none" aria-hidden="true">
          <path d="M0 35C60 28 115 45 150 68S215 72 250 62 300 62 340 66C420 68 470 20 515 28Q560 45 600 75V130H0Z" />
        </svg>
      </div>
      <main id="analizar">
      <h2>Clasificador de radiografías de tórax</h2>
      <p className="notice">
        Demostración educativa. No sirve para diagnosticar. No subas imágenes con datos personales.
      </p>

      <label
        className="drop"
        onDragOver={(e) => e.preventDefault()}
        onDrop={(e) => { e.preventDefault(); analyze(e.dataTransfer.files[0]); }}
      >
        Arrastra una radiografía o haz clic para elegirla
        <input type="file" accept="image/png,image/jpeg"
               onChange={(e) => analyze(e.target.files[0])} />
      </label>

      <p role="status">{status}</p>

      {preview && (
        <div className="grid">
          <section className="viewer">
            <figure><img src={preview} alt="Radiografía original" /><figcaption>Original</figcaption></figure>
            {map && (
              <figure><img src={map} alt={`Grad-CAM de ${selected}`} /><figcaption>Grad-CAM: {selected}</figcaption></figure>
            )}
          </section>
          <section>
            {results.map(([name, p]) => (
              <button key={name} className={name === selected ? "row active" : "row"}
                      onClick={() => explain(file, name)}>
                <span>{name}{p >= thresholds[name] ? " · sobre el umbral" : ""}</span><span>{(p * 100).toFixed(1)} %</span>
                <i style={{ width: `${p * 100}%` }} />
              </button>
            ))}
          </section>
        </div>
      )}
    </main>
    </>
  );
}