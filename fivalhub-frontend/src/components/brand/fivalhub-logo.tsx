import * as React from "react";
import { cn } from "@/lib/utils";

interface FivalHubLogoProps {
  className?: string;
  size?: number;
}

export function FivalHubLogo({ className, size = 28 }: FivalHubLogoProps) {
  return (
    <svg
      xmlns="http://www.w3.org/2000/svg"
      viewBox="0 0 64 64"
      width={size}
      height={size}
      fill="none"
      aria-hidden="true"
      className={cn("shrink-0", className)}
    >
      <rect width="64" height="64" rx="14" fill="#0F766E" />
      <path d="M12 13H28V18H17.5V22.5H26.5V27.5H17.5V37H12V13Z" fill="#FFFFFF" />
      <path d="M31.5 13H37V22.5H43V13H48.5V32.5L43 37V27.5H37V37H31.5V13Z" fill="#FFFFFF" />
      <path
        d="M12 49.5C26 50.5 40 46 51.5 35.5"
        stroke="#FFFFFF"
        strokeWidth="2.8"
        strokeLinecap="round"
      />
      <circle cx="52.5" cy="34.5" r="3.4" fill="#99F6E4" />
    </svg>
  );
}
