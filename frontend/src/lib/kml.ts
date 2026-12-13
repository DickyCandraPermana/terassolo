import { cellToBoundary } from "h3-js";
import type { AlternativeResponse, InspectResponse } from "../types/terassolo";

function escapeXml(raw: string): string {
  return raw
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&apos;");
}

function ringToKmlCoords(h3Id: string): string {
  const pts = cellToBoundary(h3Id, true);
  if (pts.length === 0) return "";
  const closed = [...pts, pts[0]];
  return closed.map(([lon, lat]) => `${lon.toFixed(6)},${lat.toFixed(6)},0`).join(" ");
}

function buildPolygonPlacemark(opts: {
  name: string;
  description: string;
  styleId: string;
  h3Id: string;
  lat: number;
  lon: number;
}): string {
  const coords = ringToKmlCoords(opts.h3Id);
  return `    <Placemark>
      <name>${escapeXml(opts.name)}</name>
      <description>${escapeXml(opts.description)}</description>
      <styleUrl>#${opts.styleId}</styleUrl>
      <MultiGeometry>
        <Point>
          <coordinates>${opts.lon.toFixed(6)},${opts.lat.toFixed(6)},0</coordinates>
        </Point>
        <Polygon>
          <tessellate>1</tessellate>
          <outerBoundaryIs>
            <LinearRing>
              <coordinates>${coords}</coordinates>
            </LinearRing>
          </outerBoundaryIs>
        </Polygon>
      </MultiGeometry>
    </Placemark>`;
}

export function downloadHexKml(
  insp: InspectResponse,
  alt?: AlternativeResponse | null
): void {
  const areaLabel = insp.kelurahan_name
    ? `${insp.kelurahan_name}, ${insp.kecamatan_name} (${insp.kabupaten_kota})`
    : `${insp.zone_name} (${insp.kabupaten_kota})`;
  const placemarks: string[] = [
    buildPolygonPlacemark({
      name: `TerasSolo - ${insp.zone_name} (#${insp.h3_id.slice(-6)})`,
      description:
        `Area: ${areaLabel} | Skor Cocok: ${insp.fit_score.toFixed(0)}/100 | ` +
        `Banjir: ${insp.flood_risk_level} | Biaya: ${insp.cost_tier} | ` +
        `Karakter: ${insp.archetype_label}`,
      styleId: alt && !alt.is_already_optimal ? "originHex" : "selectedHex",
      h3Id: insp.h3_id,
      lat: insp.lat,
      lon: insp.lon,
    }),
  ];

  if (alt && !alt.is_already_optimal) {
    const rec = alt.recommended_shift;
    placemarks.push(
      buildPolygonPlacemark({
        name: `Alternatif Lebih Nyaman - ${rec.zone_name} (#${rec.h3_id.slice(-6)})`,
        description:
          `Geser ${alt.shift_distance_m.toFixed(0)} m | Skor Cocok: ${rec.fit_score.toFixed(0)}/100 | ` +
          `Banjir: ${rec.flood_risk_level} | Biaya: ${rec.cost_tier}`,
        styleId: "recommendedHex",
        h3Id: rec.h3_id,
        lat: rec.lat,
        lon: rec.lon,
      })
    );
    placemarks.push(`    <Placemark>
      <name>Arah Geser (${alt.shift_distance_m.toFixed(0)} m)</name>
      <styleUrl>#shiftLine</styleUrl>
      <LineString>
        <tessellate>1</tessellate>
        <coordinates>${alt.origin.lon.toFixed(6)},${alt.origin.lat.toFixed(6)},0 ${rec.lon.toFixed(6)},${rec.lat.toFixed(6)},0</coordinates>
      </LineString>
    </Placemark>`);
  }

  const kml = `<?xml version="1.0" encoding="UTF-8"?>
<kml xmlns="http://www.opengis.net/kml/2.2">
  <Document>
    <name>${escapeXml(`Batas Area TerasSolo - ${insp.zone_name}`)}</name>
    <Style id="selectedHex">
      <LineStyle><color>ff6e760f</color><width>3</width></LineStyle>
      <PolyStyle><color>446e760f</color></PolyStyle>
    </Style>
    <Style id="recommendedHex">
      <LineStyle><color>ff699605</color><width>3</width></LineStyle>
      <PolyStyle><color>55699605</color></PolyStyle>
    </Style>
    <Style id="originHex">
      <LineStyle><color>ff481de1</color><width>2.5</width></LineStyle>
      <PolyStyle><color>33481de1</color></PolyStyle>
    </Style>
    <Style id="shiftLine">
      <LineStyle><color>ff88940d</color><width>3</width></LineStyle>
    </Style>
${placemarks.join("\n")}
  </Document>
</kml>
`;

  const blob = new Blob([kml], { type: "application/vnd.google-earth.kml+xml;charset=utf-8" });
  const url = URL.createObjectURL(blob);
  const slug = insp.zone_name
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-+|-+$/g, "");
  const a = document.createElement("a");
  a.href = url;
  a.download = `TerasSolo-${slug || "area"}-${insp.h3_id.slice(-6)}.kml`;
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  window.setTimeout(() => URL.revokeObjectURL(url), 1000);
}
