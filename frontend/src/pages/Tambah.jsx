import { useRef, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import useKoleksi from '../hooks/useKoleksi'

export default function Tambah() {
  const navigate = useNavigate()
  const { tambah } = useKoleksi()

  const [judul, setJudul] = useState('')
  const [kategori, setKategori] = useState('Tanaman daun')
  const [namaLatin, setNamaLatin] = useState('')
  const [frekuensiSiram, setFrekuensiSiram] = useState('')
  const [kebutuhanCahaya, setKebutuhanCahaya] = useState('')
  const [error, setError] = useState('')

  const [memuatAi, setMemuatAi] = useState(false)
  const [labelAi, setLabelAi] = useState('')
  const [galatAi, setGalatAi] = useState('')
  const abortRef = useRef(null)

  const mintaSaranAi = async () => {
    if (!judul || judul.trim().length < 3) {
      setGalatAi('Isi judul tanaman minimal 3 huruf dulu sebelum minta saran AI.')
      return
    }
    setGalatAi('')
    setLabelAi('')
    setMemuatAi(true)
    const controller = new AbortController()
    abortRef.current = controller

    try {
      const res = await fetch('http://127.0.0.1:8000/ai/saran', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ judul: judul.trim() }),
        signal: controller.signal,
      })
      if (!res.ok) throw new Error(`Gagal memuat saran AI (status ${res.status})`)
      const data = await res.json()
      setKategori(data.kategori)
      setNamaLatin(data.namaLatin)
      setFrekuensiSiram(data.frekuensiSiram)
      setKebutuhanCahaya(data.kebutuhanCahaya)
      setLabelAi(`Saran diisi oleh AI (keyakinan ${Math.round(data.keyakinan * 100)}%) — silakan periksa dan edit sebelum menyimpan.`)
    } catch (err) {
      if (err.name === 'AbortError') {
        setGalatAi('Permintaan saran AI dibatalkan.')
      } else {
        setGalatAi('Gagal menghubungi server AI. Pastikan FastAPI menyala.')
      }
    } finally {
      setMemuatAi(false)
      abortRef.current = null
    }
  }

  const batalAi = () => {
    abortRef.current?.abort()
  }

  const handleSubmit = (e) => {
    e.preventDefault()

    if (!judul.trim()) {
      setError('Judul tidak boleh kosong')
      return
    }

    tambah({
      judul,
      kategori,
      namaLatin,
      frekuensiSiram,
      kebutuhanCahaya
    })

    navigate('/koleksi')
  }

  return (
    <div className="halaman-tambah">
      <h1>Tambah Tanaman</h1>

      {error && <p role="alert">{error}</p>}

      <form onSubmit={handleSubmit}>
        <div>
          <label htmlFor="judul">Judul</label>
          <input
            id="judul"
            type="text"
            value={judul}
            onChange={(e) => setJudul(e.target.value)}
          />
          <div style={{ marginTop: '0.5rem', display: 'flex', gap: '0.5rem', alignItems: 'center' }}>
            <button type="button" onClick={mintaSaranAi} disabled={memuatAi}>
              {memuatAi ? 'Memuat saran AI...' : 'Minta Saran AI'}
            </button>
            {memuatAi && (
              <button type="button" onClick={batalAi}>Batal AI</button>
            )}
          </div>
          {galatAi && <p style={{ color: 'crimson', fontSize: '0.9rem', marginTop: '0.4rem' }}>{galatAi}</p>}
          {labelAi && (
            <p style={{ background: '#eef2f5', padding: '0.4rem 0.6rem', fontSize: '0.85rem', marginTop: '0.4rem', borderRadius: '4px' }}>
              {labelAi}
            </p>
          )}
        </div>

        <div>
          <label htmlFor="kategori">Kategori</label>
          <select
            id="kategori"
            value={kategori}
            onChange={(e) => setKategori(e.target.value)}
          >
            <option value="Tanaman daun">Tanaman daun</option>
            <option value="Sukulen">Sukulen</option>
            <option value="Paku-pakuan">Paku-pakuan</option>
            <option value="Kaktus">Kaktus</option>
          </select>
        </div>

        <div>
          <label htmlFor="namaLatin">Nama Latin</label>
          <input
            id="namaLatin"
            type="text"
            value={namaLatin}
            onChange={(e) => setNamaLatin(e.target.value)}
          />
        </div>

        <div>
          <label htmlFor="frekuensiSiram">Frekuensi Siram</label>
          <input
            id="frekuensiSiram"
            type="text"
            value={frekuensiSiram}
            onChange={(e) => setFrekuensiSiram(e.target.value)}
          />
        </div>

        <div>
          <label htmlFor="kebutuhanCahaya">Kebutuhan Cahaya</label>
          <input
            id="kebutuhanCahaya"
            type="text"
            value={kebutuhanCahaya}
            onChange={(e) => setKebutuhanCahaya(e.target.value)}
          />
        </div>

        <div style={{ marginTop: '1rem', display: 'flex', gap: '0.5rem' }}>
          <button type="submit">Simpan</button>
          <button type="button" onClick={() => navigate('/koleksi')}>Batal</button>
        </div>
      </form>
    </div>
  )
}