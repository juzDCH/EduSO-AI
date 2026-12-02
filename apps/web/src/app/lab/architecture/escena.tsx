"use client";

import { Component, Suspense, useEffect, type ReactNode } from "react";
import { Canvas, useThree, type ThreeEvent } from "@react-three/fiber";
import { OrbitControls } from "@react-three/drei";
import { ModeloLocal, type Pieza } from "@/components/pieza-3d";

export type { Pieza };

type Props = {
  pieza: Pieza;
  explosion: boolean;
  cpu: number;
  reinicio: number;
  onSelect: (pieza: Pieza) => void;
};

function Camara({ reinicio }: { reinicio: number }) {
  const { camera, controls } = useThree();
  useEffect(() => {
    camera.position.set(4.2, 3.3, 4.2);
    const orbital = controls as {
      target?: { set: (x: number, y: number, z: number) => void };
      update?: () => void;
    } | null;
    orbital?.target?.set(0, 0.15, 0);
    orbital?.update?.();
  }, [reinicio, camera, controls]);

  return (
    <OrbitControls
      makeDefault
      enablePan
      minDistance={2.8}
      maxDistance={10}
      maxPolarAngle={Math.PI / 2.05}
    />
  );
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

function Caja({
  id,
  size,
  color,
  onSelect,
}: {
  id: Pieza;
  size: [number, number, number];
  color: string;
  onSelect: (pieza: Pieza) => void;
}) {
  return (
    <mesh
      onClick={(evento: ThreeEvent<MouseEvent>) => {
        evento.stopPropagation();
        onSelect(id);
      }}
    >
      <boxGeometry args={size} />
      <meshStandardMaterial color={color} roughness={0.72} metalness={0.04} emissive={color} emissiveIntensity={0.2} />
    </mesh>
  );
}

function Bloque({
  id,
  pieza,
  position,
  size,
  color,
  tinte,
  intensidad,
  onSelect,
}: {
  id: Pieza;
  pieza: Pieza;
  position: [number, number, number];
  size: [number, number, number];
  color: string;
  tinte?: string;
  intensidad?: number;
  onSelect: (pieza: Pieza) => void;
}) {
  const elegido = pieza === id;
  return (
    <group position={position}>
      <SiFalla caja={<Caja id={id} size={size} color={color} onSelect={onSelect} />}>
        <Suspense fallback={<Caja id={id} size={size} color={color} onSelect={onSelect} />}>
          <group
            onClick={(evento: ThreeEvent<MouseEvent>) => {
              evento.stopPropagation();
              onSelect(id);
            }}
          >
            <ModeloLocal pieza={id} ancho={size[0]} fondo={size[2]} tinte={tinte} intensidad={intensidad} />
          </group>
        </Suspense>
      </SiFalla>
      {elegido ? (
        <mesh>
          <boxGeometry args={[size[0] * 1.08, Math.max(size[1], 0.28) * 1.2, size[2] * 1.08]} />
          <meshBasicMaterial color="#67e8f9" wireframe />
        </mesh>
      ) : null}
    </group>
  );
}

export default function EscenaHardware({ pieza, explosion, cpu, reinicio, onSelect }: Props) {
  const salto = explosion ? 0.62 : 0;
  const colorCpu = cpu >= 80 ? "#ef4444" : cpu >= 50 ? "#f59e0b" : "#e2e8f0";

  return (
    <Canvas
      camera={{ position: [4.2, 3.3, 4.2], fov: 42 }}
      dpr={[1, 1.5]}
      gl={{ antialias: true, powerPreference: "low-power" }}
    >
      <color attach="background" args={["#07111f"]} />
      <ambientLight intensity={0.45} />
      <directionalLight position={[5, 7, 3]} intensity={0.7} />
      <Bloque
        id="placa"
        pieza={pieza}
        position={[0, -0.28, 0]}
        size={[3.3, 0.1, 2.25]}
        color="#16324c"
        onSelect={onSelect}
      />
      <Bloque
        id="cpu"
        pieza={pieza}
        position={[-0.72, 0.08 + salto, -0.28]}
        size={[1.15, 0.22, 0.9]}
        color={colorCpu}
        tinte={colorCpu}
        intensidad={cpu >= 80 ? 0.7 : cpu >= 50 ? 0.4 : 0.16}
        onSelect={onSelect}
      />
      <Bloque
        id="ram"
        pieza={pieza}
        position={[0.72, 0.02 + salto, -0.62]}
        size={[1.2, 0.12, 0.22]}
        color="#34d399"
        onSelect={onSelect}
      />
      <Bloque
        id="ram"
        pieza={pieza}
        position={[0.72, 0.02 + salto, -0.28]}
        size={[1.2, 0.12, 0.22]}
        color="#6ee7b7"
        onSelect={onSelect}
      />
      <Bloque
        id="ssd"
        pieza={pieza}
        position={[0.2, -0.08 + salto * 0.55, 0.58]}
        size={[1.55, 0.14, 0.62]}
        color="#334155"
        onSelect={onSelect}
      />
      <Camara reinicio={reinicio} />
    </Canvas>
  );
}
