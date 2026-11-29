import { useEffect } from 'react'

export default function AboutPanel({ onClose }) {
  useEffect(() => {
    const onKey = (e) => e.key === 'Escape' && onClose()
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [onClose])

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
          <h2 id="about-title">About this map</h2>
          <button type="button" onClick={onClose} aria-label="Close">✕</button>
        </div>
        <p>
          The City of Houston calls Lower Westheimer an urban &ldquo;main street&rdquo; in its{' '}
          <a href="https://www.houstontx.gov/planning/transportation/cmp/lowerwestheimer/project" target="_blank" rel="noreferrer">
            Lower Westheimer Corridor Study
          </a>
          . The city study covers the street itself. This map looks at what lines it: each property is scored from
          positive to negative by how well what&rsquo;s on it supports community and social life.
        </p>

        <h3>Study area</h3>
        <p>
          Westheimer Road from Shepherd Drive to Bagby Street, and Elgin Street from Bagby Street to Main Street, in the
          city study&rsquo;s four segments. Segments 1 to 3 are in Montrose; segment 4 is in Midtown. The map includes
          every property in each city block that fronts the corridor, so it also shows homes on side streets behind the
          storefronts.
        </p>

        <h3>How properties are scored</h3>
        <ul className="about__list">
          <li>
            <b>Positive (+1):</b> restaurants, cafés, bars, shops, grocery and corner stores, salons and barbershops,
            gyms and studios, medical offices, personal services, schools, places of worship and libraries.
          </li>
          <li>
            <b>Neutral (0):</b> homes, offices, trade and wholesale businesses, unfinished commercial shells, and
            city or county right-of-way strips.
          </li>
          <li>
            <b>Negative (−1):</b> gas stations, smoke and vape shops, mattress stores, storage facilities, auto
            dealers and repair shops, adult stores, fast-food chains (assumed to be drive-thrus), surface parking and
            parking garages, and vacant land.
          </li>
        </ul>
        <p>
          A property with several businesses gets the average of their scores, weighted by each one&rsquo;s floor
          area, so a score can fall anywhere from −1 to +1. A property with no business on file is scored by its
          building type. Paved parking pulls a property&rsquo;s score toward −1 by the share of its land that is
          paved.
        </p>

        <h3>Data sources</h3>
        <ul className="about__list">
          <li>
            <a href="https://hcad.org/" target="_blank" rel="noreferrer">Harris Central Appraisal District (HCAD)</a>{' '}
            2024 parcel shapes, property records, buildings and business accounts.
          </li>
          <li>
            City blocks and corridor centerline from{' '}
            <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noreferrer">
              © OpenStreetMap contributors
            </a>
            . Basemap by OpenFreeMap and OpenMapTiles.
          </li>
        </ul>

        <h3>Limitations</h3>
        <ul className="about__list">
          <li>
            Business types come from HCAD&rsquo;s tax codes, not site visits. Some are approximate. For example,
            fast-food chains are assumed to have a drive-thru.
          </li>
          <li>
            HCAD business accounts list an address but no parcel. Most match a parcel exactly; tenants in strip centers
            go to the parcel with the nearest address and are marked &ldquo;Matched by nearest address.&rdquo; Some
            businesses are missing or out of date.
          </li>
          <li>Businesses with no floor area on file are counted at 2,000 sq ft, the median.</li>
          <li>
            Condominiums and other stacked properties share one outline. Clicking one lists every property in it.
          </li>
          <li>The map shows 2024 only. Earlier years are planned, to show how the street has changed.</li>
        </ul>
      </section>
    </div>
  )
}
