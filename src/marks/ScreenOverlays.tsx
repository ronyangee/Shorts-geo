import React from "react";
import { staticFile } from "remotion";
import { CameraState, worldToScreen } from "../map/Camera";
import { LonLat, MapProjectionContext } from "../map/Projection";
import { EntityItem, OverlayItem } from "../schemas/episode";
import { THEME_V2, toneToColor } from "../theme/tokens";
import { holoPop, labelIn, pointPop, ringPulse } from "../motion/presets";
import { GroundRing, HoloIconSvg } from "../icons/HoloIconRegistry";
import { GlassPanel } from "../graphics/GlassPanel";
import { MetricCard } from "../graphics/MetricCard";
import { CalendarCard } from "../graphics/CalendarCard";

export interface ActivePinState {
  id: string;
  elapsed: number;
  opacity: number;
}

export interface ActiveOverlayState {
  id: string;
  elapsed: number;
  opacity: number;
}

export const ScreenOverlays: React.FC<{
  entities: EntityItem[];
  activePins: ActivePinState[];
  overlays: OverlayItem[];
  activeOverlays: ActiveOverlayState[];
  proj: MapProjectionContext;
  camera: CameraState;
}> = ({ entities, activePins, overlays, activeOverlays, proj, camera }) => {
  const getEntityScreenPos = (entityId: string): [number, number] => {
    const ent = entities.find((e) => e.id === entityId);
    if (!ent) throw new Error(`Missing entity: ${entityId}`);
    return worldToScreen(proj.project(ent.coords as LonLat), camera);
  };

  return (
    <div
      style={{
        position: "absolute",
        inset: 0,
        pointerEvents: "none",
        overflow: "hidden",
      }}
    >
      {/* 1. City Dots + Pulse Rings (anchored in screen coords, constant size) */}
      {activePins.map((pin) => {
        const ent = entities.find((e) => e.id === pin.id);
        if (!ent || pin.opacity <= 0.01) return null;
        const [sx, sy] = worldToScreen(proj.project(ent.coords as LonLat), camera);
        const pop = pointPop(pin.elapsed);
        const pulse = ringPulse(pin.elapsed);
        const color = toneToColor(ent.tone);

        return (
          <React.Fragment key={pin.id}>
            {pulse && (
              <div
                style={{
                  position: "absolute",
                  left: sx,
                  top: sy,
                  width: pulse.radius * 2,
                  height: pulse.radius * 2,
                  borderRadius: "50%",
                  border: `3px solid ${color}`,
                  transform: "translate(-50%, -50%)",
                  opacity: pulse.opacity * pin.opacity,
                }}
              />
            )}
            <div
              style={{
                position: "absolute",
                left: sx,
                top: sy,
                transform: `translate(-50%, -50%) scale(${pop.scale})`,
                opacity: pop.opacity * pin.opacity,
              }}
            >
              <div
                style={{
                  width: 18,
                  height: 18,
                  borderRadius: "50%",
                  backgroundColor: "#FFFFFF",
                  border: `3.5px solid ${color}`,
                  boxShadow: `0 0 14px ${color}, 0 0 6px #FFFFFF`,
                }}
              />
            </div>
          </React.Fragment>
        );
      })}

      {/* 2. Overlays (Leader lines, CalloutLabels, HoloIcons, FlagPoles, MetricCards, CalendarCards) */}
      {activeOverlays.map((ao) => {
        const ov = overlays.find((o) => o.id === ao.id);
        if (!ov || ao.opacity <= 0.01) return null;

        if (ov.kind === "calloutLabel") {
          const [ax, ay] = getEntityScreenPos(ov.anchorEntityId);
          const [ox, oy] = ov.offset;
          const lx = ax + ox;
          const ly = ay + oy;
          const anim = labelIn(ao.elapsed, 8);
          return (
            <React.Fragment key={ov.id}>
              <svg
                width={1080}
                height={1920}
                style={{ position: "absolute", inset: 0, opacity: anim.opacity * ao.opacity }}
              >
                <line
                  x1={ax}
                  y1={ay}
                  x2={lx}
                  y2={ly}
                  stroke="#0A1B2A"
                  strokeWidth={4.5}
                  strokeLinecap="round"
                />
                <line
                  x1={ax}
                  y1={ay}
                  x2={lx}
                  y2={ly}
                  stroke={THEME_V2.outlineWhite}
                  strokeWidth={2.5}
                  strokeLinecap="round"
                />
                <circle cx={ax} cy={ay} r={5} fill="#FFFFFF" />
              </svg>
              <div
                style={{
                  position: "absolute",
                  left: lx,
                  top: ly,
                  transform: `translate(-50%, -50%) translateY(${anim.translateY}px)`,
                  opacity: anim.opacity * ao.opacity,
                }}
              >
                <GlassPanel radius={20} padding="10px 18px" style={{ minHeight: 62 }}>
                  <div
                    style={{
                      fontSize: 38,
                      fontWeight: 700,
                      color: THEME_V2.ink,
                      whiteSpace: "nowrap",
                    }}
                  >
                    {ov.text}
                  </div>
                  {ov.subText && (
                    <div
                      style={{
                        fontSize: 24,
                        fontWeight: 600,
                        color: THEME_V2.mutedInk,
                        whiteSpace: "nowrap",
                      }}
                    >
                      {ov.subText}
                    </div>
                  )}
                </GlassPanel>
              </div>
            </React.Fragment>
          );
        }

        if (ov.kind === "holoIcon") {
          const [ax, ay] = getEntityScreenPos(ov.anchorEntityId);
          const [ox, oy] = ov.offset ?? [0, 0];
          const px = Math.max(110, Math.min(970, ax + ox));
          const py = ay + oy;
          const anim = holoPop(ao.elapsed);
          const s = ov.scale ?? 1;

          return (
            <div
              key={ov.id}
              style={{
                position: "absolute",
                left: px,
                top: py,
                opacity: ao.opacity,
              }}
            >
              {ov.groundRing && (
                <div
                  style={{
                    position: "absolute",
                    left: 0,
                    top: 0,
                    transform: `translate(-50%, -50%) scale(${s})`,
                    opacity: anim.ringOpacity,
                  }}
                >
                  <GroundRing tone={ov.tone} />
                </div>
              )}
              <div
                style={{
                  position: "absolute",
                  left: 0,
                  top: -54 * s + anim.offsetY,
                  transform: `translate(-50%, -50%) scale(${anim.scale * s})`,
                  opacity: anim.glyphOpacity,
                }}
              >
                <HoloIconSvg
                  assetId={ov.assetId}
                  tone={ov.tone}
                  size={96}
                  glowOpacity={anim.glowOpacity}
                />
              </div>
            </div>
          );
        }

        if (ov.kind === "flagPole") {
          const [ax, ay] = getEntityScreenPos(ov.anchorEntityId);
          const [ox, oy] = ov.offset ?? [0, 0];
          const px = ax + ox;
          const py = ay + oy;
          const anim = pointPop(ao.elapsed);
          const flagSrc = staticFile(`flags/${ov.countryCode}.svg`);

          return (
            <div
              key={ov.id}
              style={{
                position: "absolute",
                left: px,
                top: py,
                transform: `translate(-50%, -100%) scale(${anim.scale * (ov.scale ?? 1)})`,
                transformOrigin: "50% 100%",
                opacity: anim.opacity * ao.opacity,
              }}
            >
              <div style={{ position: "relative", width: 108, height: 132 }}>
                {/* Pole */}
                <div
                  style={{
                    position: "absolute",
                    left: 12,
                    bottom: 0,
                    width: 4,
                    height: 126,
                    borderRadius: 2,
                    background: "linear-gradient(180deg, #FFFFFF, #9DB2C2)",
                    boxShadow: "0 0 8px rgba(255,255,255,0.65)",
                  }}
                />
                {/* Flag */}
                <img
                  src={flagSrc}
                  alt={ov.countryCode}
                  style={{
                    position: "absolute",
                    left: 16,
                    top: 6,
                    width: 90,
                    height: 64,
                    objectFit: "cover",
                    borderRadius: 6,
                    border: "2px solid rgba(255,255,255,0.85)",
                    boxShadow: "0 6px 14px rgba(0,0,0,0.45)",
                  }}
                />
                {ov.label && (
                  <div
                    style={{
                      position: "absolute",
                      left: 56,
                      top: 76,
                      transform: "translateX(-50%)",
                      fontSize: 38,
                      fontWeight: 700,
                      color: THEME_V2.ink,
                      textShadow: "0 2px 8px rgba(0,0,0,0.85), 0 0 4px #000",
                      whiteSpace: "nowrap",
                    }}
                  >
                    {ov.label}
                  </div>
                )}
              </div>
            </div>
          );
        }

        if (ov.kind === "metricCard") {
          const [x, y] = ov.screenPos
            ? ov.screenPos
            : ov.anchorEntityId
              ? getEntityScreenPos(ov.anchorEntityId)
              : [486, 540];
          return (
            <div key={ov.id} style={{ opacity: ao.opacity }}>
              <MetricCard
                title={ov.title}
                value={ov.value}
                unit={ov.unit}
                subLabel={ov.subLabel}
                tone={ov.tone}
                elapsed={ao.elapsed}
                x={x}
                y={y}
              />
            </div>
          );
        }

        if (ov.kind === "seoulCompare") {
          const anim = pointPop(ao.elapsed);
          const [sx, sy] = ov.screenPos ?? [420, 1150];
          return (
            <div
              key={ov.id}
              style={{
                position: "absolute",
                left: sx,
                top: sy,
                transform: `scale(${anim.scale})`,
                transformOrigin: "50% 50%",
                opacity: anim.opacity * ao.opacity,
                display: "flex",
                alignItems: "stretch",
                gap: 16,
              }}
            >
              {/* Seoul Silhouette x17 Card */}
              <div
                style={{
                  padding: "12px 18px",
                  borderRadius: 20,
                  background: "rgba(10, 22, 38, 0.90)",
                  backdropFilter: "blur(12px)",
                  border: "2px solid rgba(255, 208, 90, 0.78)",
                  boxShadow: "0 16px 36px rgba(0,0,0,0.45)",
                  display: "flex",
                  alignItems: "center",
                  gap: 14,
                }}
              >
                <svg width={88} height={74} viewBox="0 0 120 100">
                  <path
                    d="M 48 10 L 66 8 L 78 18 L 94 22 L 106 38 L 102 56 L 112 68 L 98 84 L 78 82 L 66 92 L 48 86 L 34 90 L 18 76 L 10 56 L 22 40 L 18 24 L 34 18 Z"
                    fill="rgba(56, 211, 255, 0.28)"
                    stroke="#38D3FF"
                    strokeWidth={4}
                    strokeLinejoin="round"
                  />
                  <path
                    d="M 14 54 Q 44 62 66 50 T 106 52"
                    fill="none"
                    stroke="#FFD05A"
                    strokeWidth={3.5}
                    strokeLinecap="round"
                  />
                </svg>
                <div>
                  <div style={{ fontSize: 20, fontWeight: 700, color: "#BAE6FD" }}>서울 면적</div>
                  <div style={{ fontSize: 38, fontWeight: 900, color: "#FFD05A", lineHeight: 1.05 }}>
                    {ov.label ?? "× 17"}
                  </div>
                </div>
              </div>

              {/* Matching Mirror Photo Card */}
              <div
                style={{
                  width: 250,
                  padding: 8,
                  borderRadius: 20,
                  background: "rgba(10, 22, 38, 0.90)",
                  border: "2px solid rgba(56, 211, 255, 0.78)",
                  boxShadow: "0 16px 36px rgba(0,0,0,0.45)",
                  display: "flex",
                  flexDirection: "column",
                  justifyContent: "space-between",
                }}
              >
                <div style={{ width: "100%", height: 102, borderRadius: 12, overflow: "hidden" }}>
                  <img
                    src={staticFile("photos/ep-015/uyuni_mirror.jpg")}
                    style={{ width: "100%", height: "100%", objectFit: "cover" }}
                  />
                </div>
                <div style={{ textAlign: "center", fontSize: 18, fontWeight: 800, color: "#FFFFFF", marginTop: 4 }}>
                  🪞 하늘 거울 사막
                </div>
              </div>
            </div>
          );
        }

        if (ov.kind === "hookShowcase") {
          const anim = pointPop(ao.elapsed);
          const [sx, sy] = ov.screenPos ?? [70, 1020];
          return (
            <div
              key={ov.id}
              style={{
                position: "absolute",
                left: sx,
                top: sy,
                width: 940,
                transform: `scale(${anim.scale})`,
                transformOrigin: "50% 50%",
                opacity: anim.opacity * ao.opacity,
                display: "flex",
                alignItems: "stretch",
                gap: 24,
              }}
            >
              {ov.variant === "whittier" && (
                <>
                  <div
                    style={{
                      width: 336,
                      height: 440,
                      padding: "22px 18px",
                      borderRadius: 28,
                      background: "rgba(10, 22, 38, 0.92)",
                      backdropFilter: "blur(12px)",
                      border: "3px solid rgba(255, 208, 90, 0.85)",
                      boxShadow: "0 20px 44px rgba(0,0,0,0.55)",
                      display: "flex",
                      flexDirection: "column",
                      alignItems: "center",
                      justifyContent: "space-between",
                    }}
                  >
                    <svg width={190} height={210} viewBox="0 0 120 132">
                      <rect x={20} y={14} width={80} height={108} rx={8} fill="#1E3A5F" stroke="#38D3FF" strokeWidth={4} />
                      <rect x={30} y={26} width={22} height={18} rx={3} fill="#FFD05A" />
                      <rect x={68} y={26} width={22} height={18} rx={3} fill="#38D3FF" />
                      <rect x={30} y={52} width={22} height={18} rx={3} fill="#38D3FF" />
                      <rect x={68} y={52} width={22} height={18} rx={3} fill="#FFD05A" />
                      <rect x={30} y={78} width={22} height={18} rx={3} fill="#FFD05A" />
                      <rect x={68} y={78} width={22} height={18} rx={3} fill="#38D3FF" />
                      <rect x={48} y={102} width={24} height={20} rx={3} fill="#93C5FD" />
                      <path d="M 14 14 L 106 14" stroke="#E0F2FE" strokeWidth={5} strokeLinecap="round" />
                    </svg>
                    <div style={{ textAlign: "center" }}>
                      <div style={{ fontSize: 28, fontWeight: 800, color: "#BAE6FD" }}>14층 아파트 1동</div>
                      <div style={{ fontSize: 40, lineHeight: 1.2, marginTop: 6 }}>🏥🏫🚔🏪</div>
                      <div style={{ fontSize: 24, fontWeight: 700, color: "#FFD05A", marginTop: 4 }}>도시 기능 올인원</div>
                    </div>
                  </div>
                  <div
                    style={{
                      width: 580,
                      height: 440,
                      padding: 12,
                      borderRadius: 28,
                      background: "rgba(10, 22, 38, 0.92)",
                      border: "3px solid rgba(56, 211, 255, 0.85)",
                      boxShadow: "0 20px 44px rgba(0,0,0,0.55)",
                      display: "flex",
                      flexDirection: "column",
                      justifyContent: "space-between",
                    }}
                  >
                    <div style={{ width: "100%", height: 356, borderRadius: 18, overflow: "hidden" }}>
                      <img src={staticFile("photos/ep-018/begich_2019.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
                    </div>
                    <div style={{ textAlign: "center", fontSize: 28, fontWeight: 800, color: "#FFFFFF", paddingBottom: 2 }}>
                      🏢 전 주민이 사는 베기치 타워
                    </div>
                  </div>
                </>
              )}
              {ov.variant === "setenil" && (
                <>
                  <div
                    style={{
                      width: 458,
                      height: 440,
                      padding: 12,
                      borderRadius: 28,
                      background: "rgba(10, 22, 38, 0.92)",
                      border: "3px solid rgba(255, 208, 90, 0.85)",
                      boxShadow: "0 20px 44px rgba(0,0,0,0.55)",
                      display: "flex",
                      flexDirection: "column",
                      justifyContent: "space-between",
                    }}
                  >
                    <div style={{ width: "100%", height: 356, borderRadius: 18, overflow: "hidden" }}>
                      <img src={staticFile("photos/ep-019/setenil_cafe.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
                    </div>
                    <div style={{ textAlign: "center", fontSize: 28, fontWeight: 800, color: "#FFD05A", paddingBottom: 2 }}>
                      🪨 거대 바위 지붕
                    </div>
                  </div>
                  <div
                    style={{
                      width: 458,
                      height: 440,
                      padding: 12,
                      borderRadius: 28,
                      background: "rgba(10, 22, 38, 0.92)",
                      border: "3px solid rgba(56, 211, 255, 0.85)",
                      boxShadow: "0 20px 44px rgba(0,0,0,0.55)",
                      display: "flex",
                      flexDirection: "column",
                      justifyContent: "space-between",
                    }}
                  >
                    <div style={{ width: "100%", height: 356, borderRadius: 18, overflow: "hidden" }}>
                      <img src={staticFile("photos/ep-019/setenil_vista.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: "50% 40%" }} />
                    </div>
                    <div style={{ textAlign: "center", fontSize: 28, fontWeight: 800, color: "#FFFFFF", paddingBottom: 2 }}>
                      🏠 바위 밑 마을 골목
                    </div>
                  </div>
                </>
              )}
              {ov.variant === "ijen" && (
                <>
                  <div
                    style={{
                      width: 336,
                      height: 440,
                      padding: "22px 18px",
                      borderRadius: 28,
                      background: "rgba(10, 22, 38, 0.92)",
                      backdropFilter: "blur(12px)",
                      border: "3px solid rgba(56, 211, 255, 0.85)",
                      boxShadow: "0 20px 44px rgba(0,0,0,0.55)",
                      display: "flex",
                      flexDirection: "column",
                      alignItems: "center",
                      justifyContent: "space-between",
                    }}
                  >
                    <svg width={200} height={200} viewBox="0 0 120 120">
                      <path d="M 12 108 L 42 54 L 78 54 L 108 108 Z" fill="#1E293B" stroke="#475569" strokeWidth={3} />
                      <path d="M 46 54 Q 60 66 74 54" fill="none" stroke="#38D3FF" strokeWidth={3} />
                      <path d="M 48 52 C 42 32 58 24 54 10 C 68 20 66 36 74 52 Z" fill="#2563EB" opacity={0.85} />
                      <path d="M 54 52 C 50 38 62 30 60 18 C 68 28 66 40 68 52 Z" fill="#60A5FA" />
                      <circle cx={42} cy={36} r={4} fill="#93C5FD" />
                      <circle cx={78} cy={30} r={3.5} fill="#38D3FF" />
                    </svg>
                    <div style={{ textAlign: "center" }}>
                      <div style={{ fontSize: 27, fontWeight: 800, color: "#BAE6FD" }}>600°C 유황 가스</div>
                      <div style={{ fontSize: 40, fontWeight: 900, color: "#38D3FF", lineHeight: 1.15, marginTop: 4 }}>
                        🔥 파란 불꽃
                      </div>
                      <div style={{ fontSize: 23, fontWeight: 700, color: "#E2E8F0", marginTop: 4 }}>산소와 만나 연소</div>
                    </div>
                  </div>
                  <div
                    style={{
                      width: 580,
                      height: 440,
                      padding: 12,
                      borderRadius: 28,
                      background: "rgba(10, 22, 38, 0.92)",
                      border: "3px solid rgba(56, 211, 255, 0.85)",
                      boxShadow: "0 20px 44px rgba(0,0,0,0.55)",
                      display: "flex",
                      flexDirection: "column",
                      justifyContent: "space-between",
                    }}
                  >
                    <div style={{ width: "100%", height: 356, borderRadius: 18, overflow: "hidden" }}>
                      <img src={staticFile("photos/ep-021/ijen_bluefire.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
                    </div>
                    <div style={{ textAlign: "center", fontSize: 28, fontWeight: 800, color: "#FFFFFF", paddingBottom: 2 }}>
                      🌋 한밤중 타오르는 푸른 불꽃
                    </div>
                  </div>
                </>
              )}
              {ov.variant === "sandwich" && (
                <>
                  <div
                    style={{
                      width: 580,
                      height: 440,
                      padding: 12,
                      borderRadius: 28,
                      background: "rgba(10, 22, 38, 0.92)",
                      border: "3px solid rgba(56, 211, 255, 0.85)",
                      boxShadow: "0 20px 44px rgba(0,0,0,0.55)",
                      display: "flex",
                      flexDirection: "column",
                      justifyContent: "space-between",
                    }}
                  >
                    <div style={{ width: "100%", height: 356, borderRadius: 18, overflow: "hidden" }}>
                      <img src={staticFile("photos/ep-022/sandwich_harbour1.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
                    </div>
                    <div style={{ textAlign: "center", fontSize: 28, fontWeight: 800, color: "#FFFFFF", paddingBottom: 2 }}>
                      🌊 모래 절벽을 때리는 대서양 파도
                    </div>
                  </div>
                  <div
                    style={{
                      width: 336,
                      height: 440,
                      padding: "28px 18px",
                      borderRadius: 28,
                      background: "rgba(10, 22, 38, 0.92)",
                      backdropFilter: "blur(12px)",
                      border: "3px solid rgba(255, 208, 90, 0.85)",
                      boxShadow: "0 20px 44px rgba(0,0,0,0.55)",
                      display: "flex",
                      flexDirection: "column",
                      alignItems: "center",
                      justifyContent: "space-between",
                    }}
                  >
                    <svg width={240} height={240} viewBox="0 0 130 120">
                      <circle cx={96} cy={28} r={14} fill="#F59E0B" opacity={0.85} />
                      <path d="M 10 102 Q 46 22 86 68 T 122 102 Z" fill="#D97706" stroke="#FFD05A" strokeWidth={3.5} />
                      <path d="M 48 102 Q 82 40 122 102 Z" fill="#B45309" opacity={0.85} />
                      <line x1={10} y1={102} x2={122} y2={102} stroke="#FFD05A" strokeWidth={3} strokeLinecap="round" />
                    </svg>
                    <div style={{ textAlign: "center" }}>
                      <div style={{ fontSize: 40, fontWeight: 900, color: "#FFD05A", lineHeight: 1.15 }}>
                        🏜️ 300m 사구
                      </div>
                    </div>
                  </div>
                </>
              )}
              {ov.variant === "uros" && (
                <>
                  <div
                    style={{
                      width: 336,
                      height: 440,
                      padding: "22px 18px",
                      borderRadius: 28,
                      background: "rgba(10, 22, 38, 0.92)",
                      backdropFilter: "blur(12px)",
                      border: "3px solid rgba(255, 208, 90, 0.85)",
                      boxShadow: "0 20px 44px rgba(0,0,0,0.55)",
                      display: "flex",
                      flexDirection: "column",
                      alignItems: "center",
                      justifyContent: "space-between",
                    }}
                  >
                    <svg width={210} height={200} viewBox="0 0 130 120">
                      <line x1={10} y1={106} x2={120} y2={106} stroke="#64748B" strokeWidth={3} />
                      <polygon points="16,106 34,62 52,106" fill="#475569" stroke="#94A3B8" strokeWidth={2.5} />
                      <text x={34} y={55} textAnchor="middle" fill="#BAE6FD" fontSize={11} fontWeight={700}>한라산 1,947m</text>
                      <polygon points="56,106 88,24 120,106" fill="#0369A1" stroke="#38D3FF" strokeWidth={3} />
                      <rect x={68} y={24} width={40} height={10} rx={4} fill="#F59E0B" />
                      <text x={88} y={16} textAnchor="middle" fill="#FFD05A" fontSize={12} fontWeight={800}>3,812m 호수</text>
                    </svg>
                    <div style={{ textAlign: "center" }}>
                      <div style={{ fontSize: 26, fontWeight: 800, color: "#BAE6FD" }}>한라산 약 2배 높이</div>
                      <div style={{ fontSize: 40, fontWeight: 900, color: "#FFD05A", lineHeight: 1.15, marginTop: 4 }}>
                        🌿 갈대 인공섬
                      </div>
                      <div style={{ fontSize: 23, fontWeight: 700, color: "#E2E8F0", marginTop: 4 }}>물 위에 뜬 마을</div>
                    </div>
                  </div>
                  <div
                    style={{
                      width: 580,
                      height: 440,
                      padding: 12,
                      borderRadius: 28,
                      background: "rgba(10, 22, 38, 0.92)",
                      border: "3px solid rgba(56, 211, 255, 0.85)",
                      boxShadow: "0 20px 44px rgba(0,0,0,0.55)",
                      display: "flex",
                      flexDirection: "column",
                      justifyContent: "space-between",
                    }}
                  >
                    <div style={{ width: "100%", height: 356, borderRadius: 18, overflow: "hidden" }}>
                      <img src={staticFile("photos/ep-023/uros_islands.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
                    </div>
                    <div style={{ textAlign: "center", fontSize: 28, fontWeight: 800, color: "#FFFFFF", paddingBottom: 2 }}>
                      🚣 갈대로 만든 배와 인공 섬
                    </div>
                  </div>
                </>
              )}
              {ov.variant === "retba" && (
                <>
                  <div
                    style={{
                      width: 336,
                      height: 440,
                      padding: "28px 18px",
                      borderRadius: 28,
                      background: "rgba(24, 10, 26, 0.92)",
                      backdropFilter: "blur(12px)",
                      border: "3px solid rgba(244, 114, 182, 0.85)",
                      boxShadow: "0 20px 44px rgba(0,0,0,0.55)",
                      display: "flex",
                      flexDirection: "column",
                      alignItems: "center",
                      justifyContent: "space-between",
                    }}
                  >
                    <svg width={220} height={220} viewBox="0 0 120 120">
                      <ellipse cx={60} cy={78} rx={48} ry={22} fill="#F472B6" stroke="#FBCFE8" strokeWidth={3} />
                      <circle cx={42} cy={46} r={10} fill="#FB7185" />
                      <circle cx={72} cy={38} r={13} fill="#F43F5E" />
                      <circle cx={60} cy={58} r={8} fill="#FDA4AF" />
                    </svg>
                    <div style={{ textAlign: "center" }}>
                      <div style={{ fontSize: 38, fontWeight: 900, color: "#FBCFE8", lineHeight: 1.15 }}>
                        🍓 40% 염분
                      </div>
                    </div>
                  </div>
                  <div
                    style={{
                      width: 580,
                      height: 440,
                      padding: 12,
                      borderRadius: 28,
                      background: "rgba(24, 10, 26, 0.92)",
                      border: "3px solid rgba(244, 114, 182, 0.85)",
                      boxShadow: "0 20px 44px rgba(0,0,0,0.55)",
                      display: "flex",
                      flexDirection: "column",
                      justifyContent: "space-between",
                    }}
                  >
                    <div style={{ width: "100%", height: 356, borderRadius: 18, overflow: "hidden" }}>
                      <img src={staticFile("photos/ep-024/retba_1.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
                    </div>
                    <div style={{ textAlign: "center", fontSize: 28, fontWeight: 800, color: "#FFFFFF", paddingBottom: 2 }}>
                      🩷 세네갈 레트바 핑크 호수
                    </div>
                  </div>
                </>
              )}
              {ov.variant === "lencois" && (
                <>
                  <div
                    style={{
                      width: 580,
                      height: 440,
                      padding: 12,
                      borderRadius: 28,
                      background: "rgba(10, 22, 38, 0.92)",
                      border: "3px solid rgba(52, 211, 153, 0.85)",
                      boxShadow: "0 20px 44px rgba(0,0,0,0.55)",
                      display: "flex",
                      flexDirection: "column",
                      justifyContent: "space-between",
                    }}
                  >
                    <div style={{ width: "100%", height: 356, borderRadius: 18, overflow: "hidden" }}>
                      <img src={staticFile("photos/ep-025/lencois_1.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
                    </div>
                    <div style={{ textAlign: "center", fontSize: 28, fontWeight: 800, color: "#FFFFFF", paddingBottom: 2 }}>
                      🏜️ 사막 사이 에메랄드빛 호수
                    </div>
                  </div>
                  <div
                    style={{
                      width: 336,
                      height: 440,
                      padding: "28px 18px",
                      borderRadius: 28,
                      background: "rgba(10, 22, 38, 0.92)",
                      backdropFilter: "blur(12px)",
                      border: "3px solid rgba(255, 208, 90, 0.85)",
                      boxShadow: "0 20px 44px rgba(0,0,0,0.55)",
                      display: "flex",
                      flexDirection: "column",
                      alignItems: "center",
                      justifyContent: "space-between",
                    }}
                  >
                    <svg width={220} height={220} viewBox="0 0 120 120">
                      <path d="M 10 92 Q 35 45 60 80 T 110 92 Z" fill="#FDE68A" />
                      <ellipse cx={60} cy={88} rx={26} ry={10} fill="#10B981" />
                      <text x={45} y={38} fontSize={28}>🌧️</text>
                    </svg>
                    <div style={{ textAlign: "center" }}>
                      <div style={{ fontSize: 38, fontWeight: 900, color: "#6EE7B7", lineHeight: 1.15 }}>
                        💧 1,550 km²
                      </div>
                    </div>
                  </div>
                </>
              )}
              {ov.variant === "dallol" && (
                <>
                  <div
                    style={{
                      width: 336,
                      height: 440,
                      padding: "28px 18px",
                      borderRadius: 28,
                      background: "rgba(14, 24, 16, 0.92)",
                      backdropFilter: "blur(12px)",
                      border: "3px solid rgba(163, 230, 53, 0.85)",
                      boxShadow: "0 20px 44px rgba(0,0,0,0.55)",
                      display: "flex",
                      flexDirection: "column",
                      alignItems: "center",
                      justifyContent: "space-between",
                    }}
                  >
                    <svg width={220} height={220} viewBox="0 0 120 120">
                      <ellipse cx={60} cy={82} rx={46} ry={20} fill="#84CC16" stroke="#BEF264" strokeWidth={3} />
                      <circle cx={45} cy={52} r={8} fill="#FACC15" />
                      <circle cx={75} cy={44} r={10} fill="#A3E635" />
                      <text x={46} y={36} fontSize={28}>🌋</text>
                    </svg>
                    <div style={{ textAlign: "center" }}>
                      <div style={{ fontSize: 38, fontWeight: 900, color: "#BEF264", lineHeight: 1.15 }}>
                        🧪 pH &lt; 1.0
                      </div>
                    </div>
                  </div>
                  <div
                    style={{
                      width: 580,
                      height: 440,
                      padding: 12,
                      borderRadius: 28,
                      background: "rgba(14, 24, 16, 0.92)",
                      border: "3px solid rgba(163, 230, 53, 0.85)",
                      boxShadow: "0 20px 44px rgba(0,0,0,0.55)",
                      display: "flex",
                      flexDirection: "column",
                      justifyContent: "space-between",
                    }}
                  >
                    <div style={{ width: "100%", height: 356, borderRadius: 18, overflow: "hidden" }}>
                      <img src={staticFile("photos/ep-026/dallol_1.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
                    </div>
                    <div style={{ textAlign: "center", fontSize: 28, fontWeight: 800, color: "#FFFFFF", paddingBottom: 2 }}>
                      🟢 형광빛 산성 온천 지대
                    </div>
                  </div>
                </>
              )}
              {ov.variant === "sailingstones" && (
                <>
                  <div
                    style={{
                      width: 580,
                      height: 440,
                      padding: 12,
                      borderRadius: 28,
                      background: "rgba(8, 10, 18, 0.94)",
                      border: "3px solid rgba(248, 113, 113, 0.85)",
                      boxShadow: "0 20px 44px rgba(0,0,0,0.7)",
                      display: "flex",
                      flexDirection: "column",
                      justifyContent: "space-between",
                    }}
                  >
                    <div style={{ width: "100%", height: 356, borderRadius: 18, overflow: "hidden" }}>
                      <img src={staticFile("photos/ep-027/racetrack_1.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", filter: "contrast(1.12) saturate(0.85)" }} />
                    </div>
                    <div style={{ textAlign: "center", fontSize: 28, fontWeight: 800, color: "#FECACA", paddingBottom: 2 }}>
                      🪨 스스로 기어간 바위의 흔적
                    </div>
                  </div>
                  <div
                    style={{
                      width: 336,
                      height: 440,
                      padding: "28px 18px",
                      borderRadius: 28,
                      background: "rgba(8, 10, 18, 0.94)",
                      backdropFilter: "blur(12px)",
                      border: "3px solid rgba(148, 163, 184, 0.75)",
                      boxShadow: "0 20px 44px rgba(0,0,0,0.7)",
                      display: "flex",
                      flexDirection: "column",
                      alignItems: "center",
                      justifyContent: "space-between",
                    }}
                  >
                    <svg width={220} height={220} viewBox="0 0 120 120">
                      <line x1={18} y1={90} x2={78} y2={62} stroke="#94A3B8" strokeWidth={5} strokeDasharray="6 6" />
                      <polygon points="74,48 98,42 106,64 82,72" fill="#475569" stroke="#CBD5E1" strokeWidth={3} />
                    </svg>
                    <div style={{ textAlign: "center" }}>
                      <div style={{ fontSize: 38, fontWeight: 900, color: "#FCA5A5", lineHeight: 1.15 }}>
                        🪨 320kg 이동
                      </div>
                    </div>
                  </div>
                </>
              )}
              {ov.variant === "natron" && (
                <>
                  <div
                    style={{
                      width: 336,
                      height: 440,
                      padding: "28px 18px",
                      borderRadius: 28,
                      background: "rgba(18, 6, 10, 0.94)",
                      backdropFilter: "blur(12px)",
                      border: "3px solid rgba(239, 68, 68, 0.85)",
                      boxShadow: "0 20px 44px rgba(0,0,0,0.7)",
                      display: "flex",
                      flexDirection: "column",
                      alignItems: "center",
                      justifyContent: "space-between",
                    }}
                  >
                    <svg width={220} height={220} viewBox="0 0 120 120">
                      <ellipse cx={60} cy={82} rx={46} ry={20} fill="#991B1B" stroke="#F87171" strokeWidth={3} />
                      <text x={38} y={56} fontSize={44}>🐦</text>
                      <text x={72} y={44} fontSize={28}>🗿</text>
                    </svg>
                    <div style={{ textAlign: "center" }}>
                      <div style={{ fontSize: 38, fontWeight: 900, color: "#FCA5A5", lineHeight: 1.15 }}>
                        ☠️ pH 10.5
                      </div>
                    </div>
                  </div>
                  <div
                    style={{
                      width: 580,
                      height: 440,
                      padding: 12,
                      borderRadius: 28,
                      background: "rgba(18, 6, 10, 0.94)",
                      border: "3px solid rgba(239, 68, 68, 0.85)",
                      boxShadow: "0 20px 44px rgba(0,0,0,0.7)",
                      display: "flex",
                      flexDirection: "column",
                      justifyContent: "space-between",
                    }}
                  >
                    <div style={{ width: "100%", height: 356, borderRadius: 18, overflow: "hidden" }}>
                      <img src={staticFile("photos/ep-028/natron_1.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", filter: "contrast(1.15) saturate(0.95)" }} />
                    </div>
                    <div style={{ textAlign: "center", fontSize: 28, fontWeight: 800, color: "#FECACA", paddingBottom: 2 }}>
                      🩸 핏빛으로 물든 나트론 호수
                    </div>
                  </div>
                </>
              )}
              {ov.variant === "crooked" && (
                <>
                  <div
                    style={{
                      width: 580,
                      height: 440,
                      padding: 12,
                      borderRadius: 28,
                      background: "rgba(8, 12, 16, 0.94)",
                      border: "3px solid rgba(110, 231, 183, 0.75)",
                      boxShadow: "0 20px 44px rgba(0,0,0,0.7)",
                      display: "flex",
                      flexDirection: "column",
                      justifyContent: "space-between",
                    }}
                  >
                    <div style={{ width: "100%", height: 356, borderRadius: 18, overflow: "hidden" }}>
                      <img src={staticFile("photos/ep-029/crooked_1.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", filter: "contrast(1.12) saturate(0.75)" }} />
                    </div>
                    <div style={{ textAlign: "center", fontSize: 28, fontWeight: 800, color: "#A7F3D0", paddingBottom: 2 }}>
                      🌲 일제히 90° 꺾인 기괴한 숲
                    </div>
                  </div>
                  <div
                    style={{
                      width: 336,
                      height: 440,
                      padding: "28px 18px",
                      borderRadius: 28,
                      background: "rgba(8, 12, 16, 0.94)",
                      backdropFilter: "blur(12px)",
                      border: "3px solid rgba(148, 163, 184, 0.75)",
                      boxShadow: "0 20px 44px rgba(0,0,0,0.7)",
                      display: "flex",
                      flexDirection: "column",
                      alignItems: "center",
                      justifyContent: "space-between",
                    }}
                  >
                    <svg width={220} height={220} viewBox="0 0 120 120">
                      <path d="M 35 104 Q 35 72 72 72 Q 86 72 86 24" fill="none" stroke="#6EE7B7" strokeWidth={10} strokeLinecap="round" />
                      <polygon points="86,10 66,38 106,38" fill="#10B981" />
                    </svg>
                    <div style={{ textAlign: "center" }}>
                      <div style={{ fontSize: 38, fontWeight: 900, color: "#A7F3D0", lineHeight: 1.15 }}>
                        ❓ 400그루
                      </div>
                    </div>
                  </div>
                </>
              )}
              {ov.variant === "guoliang" && (
                <>
                  <div
                    style={{
                      width: 336,
                      height: 440,
                      padding: "22px 18px",
                      borderRadius: 28,
                      background: "rgba(10, 22, 38, 0.92)",
                      backdropFilter: "blur(12px)",
                      border: "3px solid rgba(255, 208, 90, 0.85)",
                      boxShadow: "0 20px 44px rgba(0,0,0,0.55)",
                      display: "flex",
                      flexDirection: "column",
                      alignItems: "center",
                      justifyContent: "space-between",
                    }}
                  >
                    <svg width={200} height={200} viewBox="0 0 110 110">
                      <path d="M 60 12 L 100 28 L 96 104 L 44 104 L 54 62 Z" fill="#8B5A3C" stroke="#F59E0B" strokeWidth={3.5} strokeLinejoin="round" />
                      <path d="M 46 64 L 62 56 L 70 72 L 52 80 Z" fill="#0F172A" stroke="#FFD05A" strokeWidth={2.5} />
                      <g transform="translate(30, 48) rotate(-32)">
                        <rect x={-6} y={0} width={12} height={48} rx={4} fill="#D97706" />
                        <rect x={-20} y={-12} width={40} height={18} rx={4} fill="#E2E8F0" stroke="#FFFFFF" strokeWidth={2} />
                      </g>
                      <text x={48} y={40} fontSize={26}>💥</text>
                    </svg>
                    <div style={{ textAlign: "center" }}>
                      <div style={{ fontSize: 27, fontWeight: 800, color: "#BAE6FD" }}>주민 13명 수작업</div>
                      <div style={{ fontSize: 42, fontWeight: 900, color: "#FFD05A", lineHeight: 1.15, marginTop: 4 }}>
                        🔨 × 4,000
                      </div>
                      <div style={{ fontSize: 24, fontWeight: 700, color: "#E2E8F0", marginTop: 4 }}>5년간 절벽 굴착</div>
                    </div>
                  </div>
                  <div
                    style={{
                      width: 580,
                      height: 440,
                      padding: 12,
                      borderRadius: 28,
                      background: "rgba(10, 22, 38, 0.92)",
                      border: "3px solid rgba(56, 211, 255, 0.85)",
                      boxShadow: "0 20px 44px rgba(0,0,0,0.55)",
                      display: "flex",
                      flexDirection: "column",
                      justifyContent: "space-between",
                    }}
                  >
                    <div style={{ width: "100%", height: 356, borderRadius: 18, overflow: "hidden" }}>
                      <img src={staticFile("photos/ep-020/guoliang_road.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
                    </div>
                    <div style={{ textAlign: "center", fontSize: 28, fontWeight: 800, color: "#FFFFFF", paddingBottom: 2 }}>
                      ⛰️ 수직 절벽을 뚫은 도로
                    </div>
                  </div>
                </>
              )}
            </div>
          );
        }

        if (ov.kind === "calendarCard") {
          const [x, y] = ov.screenPos
            ? ov.screenPos
            : ov.anchorEntityId
              ? getEntityScreenPos(ov.anchorEntityId)
              : [486, 980];
          return (
            <div key={ov.id} style={{ opacity: ao.opacity }}>
              <CalendarCard
                title={ov.title}
                activeMonths={ov.activeMonths}
                valueText={ov.valueText}
                tone={ov.tone}
                elapsed={ao.elapsed}
                x={x}
                y={y}
              />
            </div>
          );
        }

        return null;
      })}
    </div>
  );
};
