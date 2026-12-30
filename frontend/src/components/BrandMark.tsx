interface BrandMarkProps {
  size?: "sm" | "md" | "lg";
  subtitle?: string;
}

/**
 * Official TerasSolo v2.0 Hex-Teras SVG Emblem & Editorial Wordmark
 * (Editorial Local Authority x Precision Cartography — DESIGN.md v2.0)
 */
export function BrandMark({ size = "md", subtitle }: BrandMarkProps) {
  const iconDim = size === "sm" ? 28 : size === "lg" ? 38 : 32;
  const wordClass =
    size === "sm"
      ? "text-base"
      : size === "lg"
      ? "text-2xl"
      : "text-lg";

  return (
    <span className="inline-flex items-center gap-2.5 select-none">
      <svg
        width={iconDim}
        height={iconDim}
        viewBox="0 0 36 36"
        fill="none"
        aria-hidden="true"
        className="shrink-0 text-[#1C1917] dark:text-[#F5F2EB]"
      >
        <path
          d="M18 2.5L31.4 10.25V25.75L18 33.5L4.6 25.75V10.25L18 2.5Z"
          stroke="currentColor"
          strokeWidth="2.2"
          strokeLinejoin="round"
        />
        <path
          d="M9.5 19.5L18 12.5L26.5 19.5"
          className="stroke-[#B44C2E] dark:stroke-[#E06D4B]"
          strokeWidth="2.4"
          strokeLinecap="round"
          strokeLinejoin="round"
        />
        <path
          d="M12.5 24.5H23.5"
          stroke="currentColor"
          strokeWidth="2"
          strokeLinecap="round"
        />
        <circle
          cx="18"
          cy="19.5"
          r="2.2"
          className="fill-[#B44C2E] dark:fill-[#E06D4B]"
        />
      </svg>
      <span className="flex flex-col leading-none">
        <span className={`${wordClass} font-extrabold tracking-tight text-[#1C1917] dark:text-[#F5F2EB]`}>
          Teras
          <em className="font-display font-semibold italic text-[#B44C2E] dark:text-[#E06D4B]">
            Solo
          </em>
        </span>
        {subtitle && (
          <span className="mt-0.5 text-[10px] font-semibold tracking-wide text-[#57534E] dark:text-[#A8A29E]">
            {subtitle}
          </span>
        )}
      </span>
    </span>
  );
}
