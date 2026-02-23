"use client";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import type { TrendData } from "@/lib/types";

function TrendArrow({ direction }: { direction: string }) {
  if (direction === "up") return <span className="text-green-600">↑</span>;
  if (direction === "down") return <span className="text-red-600">↓</span>;
  return <span className="text-muted-foreground">→</span>;
}

export function TemporalChart({ data }: { data: TrendData }) {
  const { data_points } = data;

  if (data_points.length === 0) {
    return (
      <Card>
        <CardContent className="p-12 text-center">
          <p className="text-muted-foreground">No trend data available yet</p>
        </CardContent>
      </Card>
    );
  }

  // Scale values for SVG rendering
  const values = data_points.map((d) => d.value);
  const ciLowers = data_points.map((d) => d.ci_lower);
  const ciUppers = data_points.map((d) => d.ci_upper);

  const allValues = [...values, ...ciLowers, ...ciUppers];
  const minVal = Math.min(...allValues) * 0.9;
  const maxVal = Math.max(...allValues) * 1.1;
  const range = maxVal - minVal || 1;

  const width = 600;
  const height = 200;
  const padding = { top: 10, right: 20, bottom: 30, left: 50 };
  const chartW = width - padding.left - padding.right;
  const chartH = height - padding.top - padding.bottom;

  const scaleX = (i: number) => padding.left + (i / (data_points.length - 1)) * chartW;
  const scaleY = (v: number) => padding.top + (1 - (v - minVal) / range) * chartH;

  // Build SVG paths
  const linePath = data_points
    .map((d, i) => `${i === 0 ? "M" : "L"} ${scaleX(i)} ${scaleY(d.value)}`)
    .join(" ");

  const ciPath =
    data_points.map((d, i) => `${i === 0 ? "M" : "L"} ${scaleX(i)} ${scaleY(d.ci_upper)}`).join(" ") +
    " " +
    [...data_points].reverse().map((d, i) => `L ${scaleX(data_points.length - 1 - i)} ${scaleY(d.ci_lower)}`).join(" ") +
    " Z";

  // Y-axis ticks
  const yTicks = Array.from({ length: 5 }, (_, i) => minVal + (range * i) / 4);

  // Format dates for x-axis
  const dateLabels = data_points.map((d) => {
    const date = new Date(d.timestamp);
    return `${date.getMonth() + 1}/${date.getDate()}`;
  });

  return (
    <Card>
      <CardHeader className="flex flex-row items-center justify-between">
        <div>
          <CardTitle>{data.brand_name} — {data.metric.replace(/_/g, " ")}</CardTitle>
          <p className="text-sm text-muted-foreground mt-1">
            {data_points.length} data points
          </p>
        </div>
        <div className="flex items-center gap-2">
          <TrendArrow direction={data.trend_direction} />
          {data.change_pct !== null && (
            <Badge variant={data.trend_direction === "up" ? "default" : data.trend_direction === "down" ? "destructive" : "secondary"}>
              {data.change_pct > 0 ? "+" : ""}{data.change_pct.toFixed(1)}%
            </Badge>
          )}
        </div>
      </CardHeader>
      <CardContent>
        <svg viewBox={`0 0 ${width} ${height}`} className="w-full h-auto">
          {/* CI band */}
          <path d={ciPath} fill="hsl(var(--primary))" opacity="0.1" />

          {/* Main line */}
          <path d={linePath} fill="none" stroke="hsl(var(--primary))" strokeWidth="2" />

          {/* Data points */}
          {data_points.map((d, i) => (
            <circle
              key={i}
              cx={scaleX(i)}
              cy={scaleY(d.value)}
              r="3"
              fill="hsl(var(--primary))"
            />
          ))}

          {/* Y-axis labels */}
          {yTicks.map((v, i) => (
            <text
              key={i}
              x={padding.left - 8}
              y={scaleY(v)}
              textAnchor="end"
              dominantBaseline="middle"
              className="fill-muted-foreground text-[10px]"
            >
              {(v * 100).toFixed(0)}%
            </text>
          ))}

          {/* X-axis labels */}
          {dateLabels.filter((_, i) => i % Math.ceil(data_points.length / 6) === 0 || i === data_points.length - 1).map((label, _, arr) => {
            const origIdx = dateLabels.indexOf(label);
            return (
              <text
                key={label}
                x={scaleX(origIdx)}
                y={height - 5}
                textAnchor="middle"
                className="fill-muted-foreground text-[10px]"
              >
                {label}
              </text>
            );
          })}

          {/* Axis lines */}
          <line x1={padding.left} y1={padding.top} x2={padding.left} y2={padding.top + chartH} stroke="hsl(var(--border))" />
          <line x1={padding.left} y1={padding.top + chartH} x2={padding.left + chartW} y2={padding.top + chartH} stroke="hsl(var(--border))" />
        </svg>

        <div className="mt-3 flex items-center gap-4 text-xs text-muted-foreground">
          <div className="flex items-center gap-1">
            <div className="h-0.5 w-4 bg-primary" />
            <span>Value</span>
          </div>
          <div className="flex items-center gap-1">
            <div className="h-3 w-4 bg-primary/10 rounded-sm" />
            <span>95% Confidence Interval</span>
          </div>
        </div>
      </CardContent>
    </Card>
  );
}
