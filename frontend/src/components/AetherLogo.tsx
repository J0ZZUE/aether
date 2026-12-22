interface AetherLogoProps {
  size?: number;
}

export function AetherLogo({ size = 32 }: AetherLogoProps) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 36 36"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      aria-hidden="true"
    >
      <rect width="36" height="36" rx="10" fill="var(--accent)" />
      <path
        d="M18 7L28 25.5H23.1L18 15.4L12.9 25.5H8L18 7Z"
        fill="var(--accent-contrast)"
      />
      <circle cx="18" cy="23.5" r="2.6" fill="var(--accent-contrast)" opacity="0.88" />
    </svg>
  );
}
