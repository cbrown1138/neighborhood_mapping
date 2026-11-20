export default function AboutPanel({ onClose }) {
  return (
    <div className="about-backdrop" onClick={onClose}>
      <section
        className="panel about"
        role="dialog"
        aria-modal="true"
        aria-labelledby="about-title"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="about__head">
          <h2 id="about-title">About this project</h2>
          <button type="button" onClick={onClose} aria-label="Close">✕</button>
        </div>
        <p>
          This map ranks the establishments and amenities in Montrose from positive to
          negative, based on how well they support community and social interaction.
        </p>
        <h3>Ranking rules</h3>
        <div className="placeholder-box">Ranking method goes here</div>
        <h3>Data sources</h3>
        <div className="placeholder-box">HCAD, Data Axle (details to come)</div>
        <h3>Limitations</h3>
        <div className="placeholder-box">Limitations go here</div>
      </section>
    </div>
  )
}
