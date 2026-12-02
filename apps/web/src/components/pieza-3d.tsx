"use client";

import { Component, Suspense, useEffect, useMemo, type ReactNode } from "react";
import { Canvas } from "@react-three/fiber";
import { OrbitControls, useGLTF } from "@react-three/drei";
import { Box3, Vector3, type Material, type Mesh, type MeshStandardMaterial, type Object3D } from "three";

export type Pieza = "cpu" | "ram" | "ssd" | "placa";

const ARCHIVO: Record<Pieza, string> = {
  placa: "/models/placa.glb",
  cpu: "/models/cpu.glb",
  ram: "/models/ram.glb",
  ssd: "/models/ssd.glb",
};

function clonarMateriales(objeto: Object3D) {
  objeto.traverse((hijo) => {
    const malla = hijo as Mesh;
    if (!malla.isMesh) {
      return;
    }
    if (Array.isArray(malla.material)) {
      malla.material = malla.material.map((material) => material.clone());
    } else {
      malla.material = malla.material.clone();
    }
  });
}

function teñir(objeto: Object3D, tinte: string | undefined, intensidad: number) {
  if (!tinte) {
    return;
  }
  objeto.traverse((hijo) => {
    const malla = hijo as Mesh;
    if (!malla.isMesh) {
      return;
    }
    const lista = (Array.isArray(malla.material) ? malla.material : [malla.material]) as Material[];
    for (const material of lista) {
      const estandar = material as MeshStandardMaterial;
      if (estandar.emissive) {
        estandar.emissive.set(tinte);
        estandar.emissiveIntensity = intensidad;
      }
    }
  });
}

export function ModeloLocal({
  pieza,
  ancho,
  fondo,
  giroY = 0,
  tinte,
  intensidad = 0.35,
}: {
  pieza: Pieza;
  ancho: number;
  fondo: number;
  giroY?: number;
  tinte?: string;
  intensidad?: number;
}) {
  const { scene } = useGLTF(ARCHIVO[pieza]);
  const copia = useMemo(() => {
    const clon = scene.clone(true);
    clon.rotation.set(0, giroY, 0);
    clon.scale.set(1, 1, 1);
    clon.position.set(0, 0, 0);
    clon.updateMatrixWorld(true);
    const medida = new Box3().setFromObject(clon);
    const tamano = new Vector3();
    medida.getSize(tamano);
    const escala = Math.min(ancho / Math.max(tamano.x, 0.0001), fondo / Math.max(tamano.z, 0.0001));
    clon.scale.setScalar(escala);
    clon.updateMatrixWorld(true);
    const puesta = new Box3().setFromObject(clon);
    const centro = new Vector3();
    puesta.getCenter(centro);
    clon.position.set(-centro.x, -puesta.min.y, -centro.z);
    clonarMateriales(clon);
    return clon;
  }, [scene, ancho, fondo, giroY]);

  useEffect(() => {
    teñir(copia, tinte, intensidad);
  }, [copia, tinte, intensidad]);

  return <primitive object={copia} />;
}

class SiFalla extends Component<{ caja: ReactNode; children: ReactNode }, { fallo: boolean }> {
  state = { fallo: false };

  static getDerivedStateFromError() {
    return { fallo: true };
  }

  render() {
    return this.state.fallo ? this.props.caja : this.props.children;
  }
}

export function VisorPieza({ pieza, tinte, texto }: { pieza: Pieza; tinte: string; texto: string }) {
  return (
    <div className="relative h-48 overflow-hidden rounded-xl border border-slate-800 bg-[#07111f]">
      <Canvas camera={{ position: [1.8, 1.15, 1.8], fov: 40 }} dpr={[1, 1.5]} gl={{ antialias: true, powerPreference: "low-power" }}>
        <color attach="background" args={["#07111f"]} />
        <ambientLight intensity={0.55} />
        <directionalLight position={[3, 4, 2]} intensity={0.85} />
        <SiFalla caja={null}>
          <Suspense fallback={null}>
            <ModeloLocal pieza={pieza} ancho={1.35} fondo={0.9} tinte={tinte} intensidad={0.55} />
          </Suspense>
        </SiFalla>
        <OrbitControls enablePan={false} minDistance={1.4} maxDistance={4} maxPolarAngle={Math.PI / 2.05} />
      </Canvas>
      <p className="pointer-events-none absolute bottom-2 left-3 right-3 text-xs text-slate-300">{texto}</p>
    </div>
  );
}

for (const archivo of Object.values(ARCHIVO)) {
  useGLTF.preload(archivo);
}
