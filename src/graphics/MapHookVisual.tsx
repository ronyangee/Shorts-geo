import React from "react";
import { Easing, interpolate, staticFile, useCurrentFrame } from "remotion";

export interface HookVisualConfig {
  fromFrame?: number;
  untilFrame: number;
  effect: "lightning" | "lava" | "runway" | "flight" | "mirror" | "rift" | "saltsea" | "none";
  photos: {
    src: string;
    label: string;
  }[];
}

export const MapHookVisual: React.FC<{ config: HookVisualConfig }> = ({ config }) => {
  const frame = useCurrentFrame();
  const startF = config.fromFrame ?? 0;
  if (frame < startF || frame >= config.untilFrame) return null;

  const enterP = interpolate(frame, [startF, startF + 14], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.out(Easing.cubic),
  });
  const exitP = interpolate(frame, [config.untilFrame - 12, config.untilFrame], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const masterOp = Math.min(enterP, exitP);

  // Subtle floating motion for collage cards
  const float1 = Math.sin(frame * 0.08) * 5;
  const float2 = Math.cos(frame * 0.075) * 5;

  const isLightning = config.effect === "lightning";
  const isLava = config.effect === "lava";
  const isRunway = config.effect === "runway";
  const isFlight = config.effect === "flight";
  const isMirror = config.effect === "mirror";
  const isRift = config.effect === "rift";
  const isSaltsea = config.effect === "saltsea";
  const accentColor = isLightning ? "#FFD05A" : isRunway ? "#38D3FF" : "#FF6B2B";
  const glowColor = isLightning
    ? "rgba(255, 208, 90, 0.55)"
    : isRunway || isFlight || isRift
    ? "rgba(56, 211, 255, 0.55)"
    : isMirror || isSaltsea
    ? "rgba(255, 208, 90, 0.55)"
    : "rgba(255, 107, 43, 0.65)";

  // Lightning flash cycle (every 24 frames)
  const flashCycle = frame % 24;
  const boltFlash = interpolate(flashCycle, [0, 3, 7, 11, 24], [0.25, 1, 0.35, 0.9, 0.2], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const shockScale = interpolate(flashCycle, [0, 23], [0.55, 1.55]);
  const shockOp = interpolate(flashCycle, [0, 6, 23], [0.75, 0.45, 0]);

  // Runway crossing plane & barrier cycle (48 frames loop)
  const runwayCyc = (frame % 60) / 60;
  const planeX = interpolate(runwayCyc, [0, 1], [375, 705]);
  const planeOp = interpolate(runwayCyc, [0, 0.12, 0.88, 1], [0, 1, 1, 0]);
  const barrierPulse = 0.75 + 0.25 * Math.sin(frame * 0.22);

  // Lava / fire eruption particles (7 repeating arcs)
  const lavaParticles = [
    { seed: 0, dx: -95, height: 155, emoji: "🔥", size: 46 },
    { seed: 8, dx: 85, height: 170, emoji: "🔥", size: 50 },
    { seed: 16, dx: -40, height: 205, emoji: "🌋", size: 44 },
    { seed: 24, dx: 45, height: 190, emoji: "🔥", size: 42 },
    { seed: 32, dx: -135, height: 130, emoji: "✨", size: 34 },
    { seed: 40, dx: 125, height: 140, emoji: "🔥", size: 38 },
    { seed: 12, dx: 5, height: 225, emoji: "🔥", size: 52 },
  ];

  // Lightning emoji bolts around pin
  const lightningBolts = [
    { x: 450, y: 895, delay: 0, size: 54, rot: -14 },
    { x: 635, y: 905, delay: 6, size: 50, rot: 12 },
    { x: 480, y: 1025, delay: 12, size: 46, rot: -8 },
    { x: 610, y: 1020, delay: 18, size: 48, rot: 15 },
    { x: 540, y: 830, delay: 9, size: 56, rot: 4 },
  ];

  return (
    <div style={{ position: "absolute", inset: 0, pointerEvents: "none", opacity: masterOp }}>
      {/* SVG Effects Layer: connector line + pin pulse + lightning bolts / lava glow */}
      <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0 }}>
        <defs>
          <radialGradient id="hookPinGlow" cx="50%" cy="50%" r="50%">
            <stop offset="0%" stopColor={accentColor} stopOpacity="0.6" />
            <stop offset="100%" stopColor={accentColor} stopOpacity="0" />
          </radialGradient>
        </defs>

        {/* Connector arc from photo collage to map pin */}
        <path
          d="M 540 695 Q 540 815 540 935"
          fill="none"
          stroke={accentColor}
          strokeWidth={3.5}
          strokeDasharray="10 8"
          opacity={0.75}
        />

        {/* Pulsing energy ring at map pin (540, 960) */}
        <circle cx={540} cy={960} r={115} fill="url(#hookPinGlow)" opacity={0.85} />
        <circle
          cx={540}
          cy={960}
          r={60 * shockScale}
          fill="none"
          stroke={accentColor}
          strokeWidth={4}
          opacity={shockOp}
        />

        {/* Mirror shimmer for ep-015 */}
        {isMirror && (
          <g opacity={0.9}>
            <ellipse cx={540} cy={960} rx={130} ry={48} fill="none" stroke="#FFD05A" strokeWidth={3.5} strokeDasharray="12 8" />
            <line x1={420} y1={960} x2={660} y2={960} stroke="#BAE6FD" strokeWidth={2.5} opacity={0.7} />
          </g>
        )}

        {/* Rift plate-split indicator for ep-016 */}
        {isRift && (
          <g opacity={0.95}>
            <path d="M 525 845 L 552 910 L 528 965 L 555 1025 L 535 1075" fill="none" stroke="#38D3FF" strokeWidth={5} strokeLinecap="round" />
            <line x1={430} y1={960} x2={495} y2={960} stroke="#FFD05A" strokeWidth={4} strokeDasharray="8 6" />
            <line x1={585} y1={960} x2={650} y2={960} stroke="#38D3FF" strokeWidth={4} strokeDasharray="8 6" />
          </g>
        )}

        {/* Saltsea buoyancy ring for ep-017 */}
        {isSaltsea && (
          <g opacity={0.92}>
            <path d="M 420 975 Q 480 945 540 975 T 660 975" fill="none" stroke="#38D3FF" strokeWidth={5} strokeLinecap="round" />
            <path d="M 445 1010 Q 500 985 540 1010 T 635 1010" fill="none" stroke="#FFD05A" strokeWidth={3.5} strokeLinecap="round" />
          </g>
        )}

        {/* Flight arc indicator for ep-014 */}
        {isMirror && (
        <>
          <div style={{ position: "absolute", left: 430, top: 925, transform: `translate(-50%, -50%) scale(${0.92 + 0.14 * barrierPulse})`, fontSize: 44 }}>✨</div>
          <div style={{ position: "absolute", left: 650, top: 925, transform: `translate(-50%, -50%) scale(${0.92 + 0.14 * barrierPulse})`, fontSize: 44 }}>✨</div>
          <div style={{ position: "absolute", left: 540, top: 1045, transform: "translate(-50%, -50%)", padding: "6px 18px", borderRadius: 999, background: "rgba(6, 18, 32, 0.88)", border: "1.5px solid #FFD05A", fontSize: 26, fontWeight: 800, color: "#FFD05A" }}>
            🪞 10,582 km² 하늘 거울
          </div>
        </>
      )}
      {isRift && (
        <>
          <div style={{ position: "absolute", left: 425, top: 960, transform: `translate(-50%, -50%) translateX(${-8 * barrierPulse}px)`, fontSize: 40 }}>⬅️</div>
          <div style={{ position: "absolute", left: 655, top: 960, transform: `translate(-50%, -50%) translateX(${8 * barrierPulse}px)`, fontSize: 40 }}>➡️</div>
          <div style={{ position: "absolute", left: 540, top: 1065, transform: "translate(-50%, -50%)", padding: "6px 18px", borderRadius: 999, background: "rgba(6, 18, 32, 0.88)", border: "1.5px solid #38D3FF", fontSize: 26, fontWeight: 800, color: "#38D3FF" }}>
            🌊 연 2cm 대륙 이동
          </div>
        </>
      )}
      {isSaltsea && (
        <>
          <div style={{ position: "absolute", left: 440, top: 920, transform: `translate(-50%, -50%) translateY(${-6 * barrierPulse}px)`, fontSize: 44 }}>🧂</div>
          <div style={{ position: "absolute", left: 640, top: 920, transform: `translate(-50%, -50%) translateY(${6 * barrierPulse}px)`, fontSize: 44 }}>🏊</div>
          <div style={{ position: "absolute", left: 540, top: 1055, transform: "translate(-50%, -50%)", padding: "6px 18px", borderRadius: 999, background: "rgba(6, 18, 32, 0.88)", border: "1.5px solid #FFD05A", fontSize: 26, fontWeight: 800, color: "#FFD05A" }}>
            🧂 해발 -430m · 염분 34%
          </div>
        </>
      )}
      {isFlight && (
          <g opacity={0.95}>
            <path d="M 410 990 Q 540 875 670 990" fill="none" stroke="#38D3FF" strokeWidth={5} strokeDasharray="14 10" strokeLinecap="round" />
            <circle cx={410} cy={990} r={10} fill="#FFD05A" />
            <circle cx={670} cy={990} r={10} fill="#38D3FF" />
          </g>
        )}

        {/* Runway & Road crossing indicator for ep-013 */}
        {isRunway && (
          <g opacity={0.92}>
            <line x1={390} y1={960} x2={690} y2={960} stroke="#38D3FF" strokeWidth={6} strokeDasharray="16 10" strokeLinecap="round" />
            <line x1={540} y1={845} x2={540} y2={1075} stroke="#FFD05A" strokeWidth={5} strokeDasharray="10 8" strokeLinecap="round" />
            <circle cx={540} cy={960} r={16} fill="none" stroke="#FF5A5F" strokeWidth={4} opacity={barrierPulse} />
          </g>
        )}

        {/* Extra SVG lightning arcs for ep-011 */}
        {isLightning && (
          <g opacity={boltFlash}>
            <path
              d="M 515 790 L 490 865 L 525 865 L 500 945 L 560 850 L 525 850 Z"
              fill="#FFD05A"
              stroke="#FFFFFF"
              strokeWidth={2}
            />
            <path
              d="M 595 820 L 575 880 L 600 880 L 580 940"
              fill="none"
              stroke="#FFE885"
              strokeWidth={4.5}
              strokeLinecap="round"
            />
          </g>
        )}
      </svg>

      {/* Emoji / Particle Effects around map pin */}
      {isLightning &&
        lightningBolts.map((b, idx) => {
          const cyc = (frame + b.delay) % 24;
          const pop = interpolate(cyc, [0, 4, 14, 24], [0.4, 1.2, 0.85, 0.4], {
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
          });
          const op = interpolate(cyc, [0, 3, 12, 24], [0.15, 1, 0.7, 0.15], {
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
          });
          return (
            <div
              key={idx}
              style={{
                position: "absolute",
                left: b.x,
                top: b.y,
                transform: `translate(-50%, -50%) scale(${pop}) rotate(${b.rot}deg)`,
                fontSize: b.size,
                opacity: op,
                filter: `drop-shadow(0 0 14px ${glowColor})`,
              }}
            >
              ⚡
            </div>
          );
        })}

      {isLava &&
        lavaParticles.map((p, idx) => {
          const cyc = (frame + p.seed) % 48;
          const prog = cyc / 48;
          const easeOut = 1 - Math.pow(1 - prog, 2);
          const x = 540 + p.dx * easeOut;
          const y = 960 - p.height * Math.sin(prog * Math.PI * 0.85);
          const scale = interpolate(prog, [0, 0.25, 0.85, 1], [0.45, 1.18, 0.9, 0.3]);
          const op = interpolate(prog, [0, 0.15, 0.75, 1], [0, 1, 0.9, 0]);
          return (
            <div
              key={idx}
              style={{
                position: "absolute",
                left: x,
                top: y,
                transform: `translate(-50%, -50%) scale(${scale})`,
                fontSize: p.size,
                opacity: op,
                filter: `drop-shadow(0 0 16px ${glowColor})`,
              }}
            >
              {p.emoji}
            </div>
          );
        })}

      {isRunway && (
        <>
          <div
            style={{
              position: "absolute",
              left: planeX,
              top: 960,
              transform: "translate(-50%, -50%) rotate(45deg)",
              fontSize: 52,
              opacity: planeOp,
              filter: "drop-shadow(0 0 16px rgba(56, 211, 255, 0.85))",
            }}
          >
            ✈️
          </div>
          <div
            style={{
              position: "absolute",
              left: 540,
              top: 1055,
              transform: `translate(-50%, -50%) scale(${0.92 + 0.12 * barrierPulse})`,
              fontSize: 42,
              filter: "drop-shadow(0 0 12px rgba(255, 90, 95, 0.8))",
            }}
          >
            🚧
          </div>
          <svg
            width={120}
            height={140}
            viewBox="-60 -80 120 140"
            style={{
              position: "absolute",
              left: 540,
              top: 1075,
              transform: `translate(-50%, -50%) scale(${0.96 + 0.06 * barrierPulse})`,
              overflow: "visible",
            }}
          >
            <defs>
              <linearGradient id="headlightCone" x1="0%" y1="100%" x2="0%" y2="0%">
                <stop offset="0%" stopColor="#FEF08A" stopOpacity="0.85" />
                <stop offset="100%" stopColor="#FEF08A" stopOpacity="0" />
              </linearGradient>
            </defs>
            {/* Upward headlight beams pointing toward the barrier */}
            <polygon points="-14,-28 -30,-78 -2,-78 -6,-28" fill="url(#headlightCone)" />
            <polygon points="6,-28 2,-78 30,-78 14,-28" fill="url(#headlightCone)" />
            {/* Car body facing UP */}
            <rect x={-19} y={-28} width={38} height={58} rx={10} fill="#EF4444" stroke="#FFFFFF" strokeWidth={2.5} />
            {/* Windshield (front/top) */}
            <path d="M -13 -14 L 13 -14 L 11 -2 L -11 -2 Z" fill="#BAE6FD" />
            {/* Roof & rear window */}
            <rect x={-11} y={0} width={22} height={15} rx={4} fill="#DC2626" />
            <rect x={-10} y={17} width={20} height={6} rx={2} fill="#7DD3FC" opacity={0.8} />
            {/* Front headlights (TOP) */}
            <circle cx={-12} cy={-26} r={4} fill="#FEF08A" />
            <circle cx={12} cy={-26} r={4} fill="#FEF08A" />
            {/* Rear brake lights (BOTTOM) */}
            <rect x={-14} y={27} width={8} height={3.5} rx={1.5} fill="#FF3B30" />
            <rect x={6} y={27} width={8} height={3.5} rx={1.5} fill="#FF3B30" />
          </svg>
        </>
      )}

      {isMirror && (
        <>
          <div style={{ position: "absolute", left: 430, top: 925, transform: `translate(-50%, -50%) scale(${0.92 + 0.14 * barrierPulse})`, fontSize: 44 }}>✨</div>
          <div style={{ position: "absolute", left: 650, top: 925, transform: `translate(-50%, -50%) scale(${0.92 + 0.14 * barrierPulse})`, fontSize: 44 }}>✨</div>
          <div style={{ position: "absolute", left: 540, top: 1045, transform: "translate(-50%, -50%)", padding: "6px 18px", borderRadius: 999, background: "rgba(6, 18, 32, 0.88)", border: "1.5px solid #FFD05A", fontSize: 26, fontWeight: 800, color: "#FFD05A" }}>
            🪞 10,582 km² 하늘 거울
          </div>
        </>
      )}
      {isRift && (
        <>
          <div style={{ position: "absolute", left: 425, top: 960, transform: `translate(-50%, -50%) translateX(${-8 * barrierPulse}px)`, fontSize: 40 }}>⬅️</div>
          <div style={{ position: "absolute", left: 655, top: 960, transform: `translate(-50%, -50%) translateX(${8 * barrierPulse}px)`, fontSize: 40 }}>➡️</div>
          <div style={{ position: "absolute", left: 540, top: 1065, transform: "translate(-50%, -50%)", padding: "6px 18px", borderRadius: 999, background: "rgba(6, 18, 32, 0.88)", border: "1.5px solid #38D3FF", fontSize: 26, fontWeight: 800, color: "#38D3FF" }}>
            🌊 연 2cm 대륙 이동
          </div>
        </>
      )}
      {isSaltsea && (
        <>
          <div style={{ position: "absolute", left: 440, top: 920, transform: `translate(-50%, -50%) translateY(${-6 * barrierPulse}px)`, fontSize: 44 }}>🧂</div>
          <div style={{ position: "absolute", left: 640, top: 920, transform: `translate(-50%, -50%) translateY(${6 * barrierPulse}px)`, fontSize: 44 }}>🏊</div>
          <div style={{ position: "absolute", left: 540, top: 1055, transform: "translate(-50%, -50%)", padding: "6px 18px", borderRadius: 999, background: "rgba(6, 18, 32, 0.88)", border: "1.5px solid #FFD05A", fontSize: 26, fontWeight: 800, color: "#FFD05A" }}>
            🧂 해발 -430m · 염분 34%
          </div>
        </>
      )}
      {isFlight && (
        <>
          <div
            style={{
              position: "absolute",
              left: interpolate(runwayCyc, [0, 1], [410, 670]),
              top: 990 - 65 * Math.sin(runwayCyc * Math.PI),
              transform: `translate(-50%, -50%) rotate(${interpolate(runwayCyc, [0, 0.5, 1], [15, 45, 75])}deg)`,
              fontSize: 52,
              opacity: planeOp,
              filter: "drop-shadow(0 0 16px rgba(56, 211, 255, 0.85))",
            }}
          >
            ✈️
          </div>
          <div
            style={{
              position: "absolute",
              left: 540,
              top: 855,
              transform: `translate(-50%, -50%) scale(${0.95 + 0.08 * barrierPulse})`,
              padding: "6px 18px",
              borderRadius: 999,
              background: "rgba(6, 18, 32, 0.88)",
              border: "1.5px solid #FFD05A",
              fontSize: 26,
              fontWeight: 800,
              color: "#FFD05A",
            }}
          >
            ⏱️ 57초 · 2.7km
          </div>
        </>
      )}

      {/* Single Large Hero Photo Frame (when photos.length === 1) */}
      {config.photos.length === 1 && config.photos[0] && (
        <div
          style={{
            position: "absolute",
            left: 170,
            right: 170,
            top: 235 + float1,
            padding: "12px 12px 16px",
            borderRadius: 26,
            background: "rgba(10, 22, 38, 0.90)",
            border: `3px solid ${accentColor}`,
            boxShadow: `0 26px 56px rgba(0,0,0,0.62), 0 0 36px ${glowColor}`,
            transform: `rotate(-1deg) scale(${0.92 + 0.08 * enterP})`,
          }}
        >
          <div style={{ width: "100%", height: 390, borderRadius: 18, overflow: "hidden" }}>
            <img
              src={staticFile(config.photos[0].src)}
              style={{ width: "100%", height: "100%", objectFit: "cover" }}
            />
          </div>
          <div
            style={{
              marginTop: 12,
              textAlign: "center",
              fontSize: 30,
              fontWeight: 800,
              color: "#FFFFFF",
              letterSpacing: "-0.01em",
            }}
          >
            {isMirror ? "🪞 " : ""}{config.photos[0].label}
          </div>
        </div>
      )}

      {/* Collage Photo Frames (Polaroid / Glass Picture-Frame Style) */}
      {config.photos.length > 1 && config.photos[0] && (
        <div
          style={{
            position: "absolute",
            left: 88,
            top: 430 + float1,
            width: 420,
            padding: "10px 10px 14px",
            borderRadius: 24,
            background: "rgba(10, 22, 38, 0.88)",
            border: `2.5px solid ${accentColor}`,
            boxShadow: `0 22px 48px rgba(0,0,0,0.55), 0 0 28px ${glowColor}`,
            transform: `rotate(-4.5deg) scale(${0.9 + 0.1 * enterP})`,
          }}
        >
          <div style={{ width: "100%", height: 200, borderRadius: 16, overflow: "hidden" }}>
            <img
              src={staticFile(config.photos[0].src)}
              style={{ width: "100%", height: "100%", objectFit: "cover" }}
            />
          </div>
          <div
            style={{
              marginTop: 8,
              textAlign: "center",
              fontSize: 24,
              fontWeight: 800,
              color: "#FFFFFF",
              letterSpacing: "-0.01em",
            }}
          >
            {isLightning ? "⚡ " : isRunway || isFlight ? "✈️ " : isMirror ? "🪞 " : isRift ? "🌊 " : isSaltsea ? "🧂 " : "🔥 "}
            {config.photos[0].label}
          </div>
        </div>
      )}

      {config.photos[1] && (
        <div
          style={{
            position: "absolute",
            right: 88,
            top: 460 + float2,
            width: 420,
            padding: "10px 10px 14px",
            borderRadius: 24,
            background: "rgba(10, 22, 38, 0.88)",
            border: "2.5px solid rgba(255, 255, 255, 0.85)",
            boxShadow: "0 22px 48px rgba(0,0,0,0.55)",
            transform: `rotate(4.5deg) scale(${0.9 + 0.1 * enterP})`,
          }}
        >
          <div style={{ width: "100%", height: 195, borderRadius: 16, overflow: "hidden" }}>
            <img
              src={staticFile(config.photos[1].src)}
              style={{ width: "100%", height: "100%", objectFit: "cover" }}
            />
          </div>
          <div
            style={{
              marginTop: 8,
              textAlign: "center",
              fontSize: 23,
              fontWeight: 800,
              color: accentColor,
              letterSpacing: "-0.01em",
            }}
          >
            {config.photos[1].label}
          </div>
        </div>
      )}
    </div>
  );
};
