import { ImageResponse } from "next/og";

export const size = {
  width: 96,
  height: 96,
};
export const contentType = "image/png";

export default function Icon() {
  return new ImageResponse(
    (
      <div
        style={{
          width: "100%",
          height: "100%",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          backgroundColor: "transparent",
        }}
      >
        <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="96" height="96" fill="none">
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
      </div>
    ),
    { ...size },
  );
}
