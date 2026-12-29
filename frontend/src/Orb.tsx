// The wireframe globe and star in the header. Decoration only.
function Orb() {
  return (
    <svg className="orb" viewBox="0 0 146 146" aria-hidden="true">
      <defs>
        <linearGradient id="chrome" x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" stopColor="#E8E3D3" />
          <stop offset="40%" stopColor="#BFC8D6" />
          <stop offset="70%" stopColor="#7AC4E5" />
          <stop offset="100%" stopColor="#E388C6" />
        </linearGradient>
      </defs>
      <g transform="rotate(-18 73 73)" fill="none" stroke="#BFC8D6" strokeWidth="1.2">
        <circle cx="73" cy="73" r="46" stroke="#7AC4E5" />
        <ellipse cx="73" cy="73" rx="22" ry="46" />
        <ellipse cx="73" cy="73" rx="46" ry="18" />
        <line x1="27" y1="73" x2="119" y2="73" />
      </g>
      <ellipse
        cx="73"
        cy="73"
        rx="60"
        ry="14"
        transform="rotate(-24 73 73)"
        fill="none"
        stroke="url(#chrome)"
        strokeWidth="2"
      />
      <path
        d="M108 16 L112 31 L127 35 L112 39 L108 54 L104 39 L89 35 L104 31 Z"
        fill="url(#chrome)"
      />
      <path
        d="M32 104 L34 111 L41 113 L34 115 L32 122 L30 115 L23 113 L30 111 Z"
        fill="#E388C6"
      />
    </svg>
  )
}

export default Orb
