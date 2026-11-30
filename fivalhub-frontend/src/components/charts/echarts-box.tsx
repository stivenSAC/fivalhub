"use client";

import * as React from "react";
import * as echarts from "echarts";
import { useAuth } from "@/features/auth/auth-provider";
import { cn } from "@/lib/utils";

interface EChartsBoxProps {
  option: echarts.EChartsOption;
  className?: string;
  height?: number;
}

export function EChartsBox({ option, className, height = 340 }: EChartsBoxProps) {
  const containerRef = React.useRef<HTMLDivElement | null>(null);
  const chartRef = React.useRef<echarts.ECharts | null>(null);
  const { themeMode } = useAuth();

  React.useEffect(() => {
    const el = containerRef.current;
    if (!el) return;

    const chart = echarts.init(el, undefined, { renderer: "canvas" });
    chartRef.current = chart;

    const resizeObserver = new ResizeObserver(() => {
      chart.resize();
    });
    resizeObserver.observe(el);

    return () => {
      resizeObserver.disconnect();
      chart.dispose();
      chartRef.current = null;
    };
  }, []);

  React.useEffect(() => {
    const chart = chartRef.current;
    if (!chart) return;
    chart.setOption(option, { notMerge: true });
  }, [option, themeMode]);

  return (
    <div
      ref={containerRef}
      style={{ height: `${height}px` }}
      className={cn("w-full", className)}
    />
  );
}
