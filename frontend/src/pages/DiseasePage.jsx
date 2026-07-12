import { useState, useCallback } from 'react'
import { useTranslation } from 'react-i18next'
import { useDropzone } from 'react-dropzone'
import { diseaseAPI } from '../services/api'
import { Microscope, Upload, ImagePlus, Loader2, AlertTriangle, CheckCircle, Leaf, X } from 'lucide-react'
import toast from 'react-hot-toast'
import ReactMarkdown from 'react-markdown'

const CROPS = ['Rice','Wheat','Maize','Tomato','Potato','Onion','Cotton','Sugarcane','Soybean','Groundnut','Chili','Turmeric','Banana']

const SEVERITY_COLOR = {
  low:      'badge-green',
  medium:   'badge-amber',
  high:     'badge-red',
  critical: 'badge-red',
}

export default function DiseasePage() {
  const { t } = useTranslation()
  const [crop, setCrop]         = useState('Rice')
  const [image, setImage]       = useState(null)
  const [preview, setPreview]   = useState(null)
  const [symptoms, setSymptoms] = useState('')
  const [mode, setMode]         = useState('image')   // 'image' | 'text'
  const [loading, setLoading]   = useState(false)
  const [result, setResult]     = useState(null)

  const onDrop = useCallback(files => {
    const f = files[0]
    if (!f) return
    setImage(f)
    setPreview(URL.createObjectURL(f))
    setResult(null)
  }, [])

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop, accept: { 'image/*': ['.jpg','.jpeg','.png','.webp'] }, maxFiles: 1
  })

  const detect = async () => {
    setLoading(true)
    setResult(null)
    try {
      let res
      if (mode === 'image' && image) {
        res = await diseaseAPI.detectFromImage(crop, image)
      } else if (mode === 'text' && symptoms.trim()) {
        res = await diseaseAPI.diagnoseSymptoms(symptoms, crop)
      } else {
        toast.error('Please upload an image or describe symptoms')
        return
      }
      setResult(res.data)
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Detection failed. Try again.')
    } finally {
      setLoading(false)
    }
  }

  const structured = result?.data || {}
  const confidence = structured.confidence ? Math.round(structured.confidence * 100) : null
  const severity   = structured.severity?.toLowerCase()

  return (
    <div className="space-y-6 max-w-3xl mx-auto animate-fade-in">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-white flex items-center gap-2">
          <Microscope className="text-red-400" size={24} /> {t('disease.title')}
        </h1>
        <p className="text-gray-400 text-sm mt-1">{t('disease.subtitle')}</p>
      </div>

      {/* Mode tabs */}
      <div className="flex gap-1 bg-gray-900 border border-gray-800 rounded-xl p-1 w-fit">
        {['image','text'].map(m => (
          <button key={m} onClick={() => setMode(m)}
            className={`px-4 py-1.5 rounded-lg text-sm font-medium transition-all ${
              mode===m ? 'bg-primary-600 text-white' : 'text-gray-400 hover:text-white'
            }`}>
            {m === 'image' ? '📸 Image Upload' : '📝 Describe Symptoms'}
          </button>
        ))}
      </div>

      <div className="card space-y-4">
        {/* Crop select */}
        <div>
          <label className="block text-xs font-medium text-gray-400 mb-1.5">{t('disease.select_crop')}</label>
          <div className="flex flex-wrap gap-2">
            {CROPS.map(c => (
              <button key={c} onClick={() => setCrop(c)}
                className={`px-3 py-1 rounded-lg text-xs font-medium border transition-all ${
                  crop===c
                    ? 'bg-primary-600 border-primary-600 text-white'
                    : 'bg-gray-800 border-gray-700 text-gray-300 hover:border-gray-500'
                }`}>
                {c}
              </button>
            ))}
          </div>
        </div>

        {mode === 'image' ? (
          <div>
            <label className="block text-xs font-medium text-gray-400 mb-1.5">{t('disease.upload_title')}</label>
            <div {...getRootProps()}
              className={`relative flex flex-col items-center justify-center gap-3 rounded-xl border-2 border-dashed p-8 cursor-pointer transition-all ${
                isDragActive ? 'border-primary-500 bg-primary-900/10' : 'border-gray-700 hover:border-gray-500'
              }`}>
              <input {...getInputProps()} />
              {preview ? (
                <>
                  <img src={preview} alt="crop" className="max-h-48 rounded-lg object-contain" />
                  <button onClick={e => { e.stopPropagation(); setImage(null); setPreview(null) }}
                    className="absolute top-2 right-2 text-gray-500 hover:text-white bg-gray-800 rounded-full p-1">
                    <X size={14} />
                  </button>
                  <p className="text-xs text-gray-500">{image?.name}</p>
                </>
              ) : (
                <>
                  <div className="p-4 rounded-2xl bg-gray-800"><ImagePlus size={24} className="text-gray-500" /></div>
                  <p className="text-sm text-gray-400">{t('disease.upload_desc')}</p>
                  <p className="text-xs text-gray-600">JPEG / PNG / WebP, max 10 MB</p>
                </>
              )}
            </div>
          </div>
        ) : (
          <div>
            <label className="block text-xs font-medium text-gray-400 mb-1.5">{t('disease.or_describe')}</label>
            <textarea rows={4} value={symptoms} onChange={e => setSymptoms(e.target.value)}
              placeholder={t('disease.symptom_placeholder')}
              className="input-field resize-none" />
          </div>
        )}

        <button onClick={detect} disabled={loading || (mode==='image' && !image) || (mode==='text' && !symptoms.trim())}
          className="btn-primary w-full flex items-center justify-center gap-2 py-2.5">
          {loading ? <Loader2 size={16} className="animate-spin" /> : <Microscope size={16} />}
          {loading ? 'Analyzing with IBM Granite 4.0...' : t('disease.detect_btn')}
        </button>
      </div>

      {/* Result */}
      {result && (
        <div className="card space-y-5 animate-fade-in border-gray-700">
          <div className="flex items-start justify-between">
            <h2 className="text-lg font-bold text-white flex items-center gap-2">
              {severity === 'low' ? <CheckCircle size={18} className="text-green-400" /> : <AlertTriangle size={18} className="text-amber-400" />}
              {t('disease.diagnosis_title')}
            </h2>
            {confidence && (
              <span className={SEVERITY_COLOR[severity] || 'badge-blue'}>
                {confidence}% confident
              </span>
            )}
          </div>

          {/* Structured data */}
          {structured.disease_name && (
            <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
              <div className="bg-gray-800 rounded-xl p-3">
                <p className="text-xs text-gray-500">{t('disease.disease_name')}</p>
                <p className="text-sm font-semibold text-white mt-1">{structured.disease_name}</p>
                {structured.local_name && <p className="text-xs text-gray-400">{structured.local_name}</p>}
              </div>
              <div className="bg-gray-800 rounded-xl p-3">
                <p className="text-xs text-gray-500">{t('disease.severity')}</p>
                <span className={`mt-1 ${SEVERITY_COLOR[severity] || 'badge-blue'}`}>{severity}</span>
              </div>
              {structured.estimated_yield_loss && (
                <div className="bg-gray-800 rounded-xl p-3">
                  <p className="text-xs text-gray-500">{t('disease.yield_loss')}</p>
                  <p className="text-sm font-semibold text-red-400 mt-1">{structured.estimated_yield_loss}</p>
                </div>
              )}
            </div>
          )}

          {/* AI text response */}
          {result.response && (
            <div className="prose prose-invert prose-sm max-w-none">
              <ReactMarkdown>{result.response}</ReactMarkdown>
            </div>
          )}

          {/* Chemical treatment */}
          {structured.chemical_treatment?.length > 0 && (
            <div>
              <h3 className="text-sm font-semibold text-white mb-2">💊 {t('disease.chemical')}</h3>
              <div className="space-y-2">
                {structured.chemical_treatment.map((t, i) => (
                  <div key={i} className="bg-gray-800 rounded-lg px-3 py-2 text-sm text-gray-300">
                    <span className="font-medium text-white">{t.product}</span>: {t.dose} — {t.schedule}
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Organic treatment */}
          {structured.organic_treatment?.length > 0 && (
            <div>
              <h3 className="text-sm font-semibold text-white mb-2">🌿 {t('disease.organic')}</h3>
              <ul className="list-disc list-inside space-y-1">
                {structured.organic_treatment.map((o, i) => (
                  <li key={i} className="text-sm text-gray-300">{o}</li>
                ))}
              </ul>
            </div>
          )}

          <div className="pt-2 border-t border-gray-800 flex items-center gap-2">
            <Leaf size={12} className="text-primary-400" />
            <span className="text-xs text-gray-500">
              Sources: {(result.sources || ['ICAR Plant Pathology', 'KVK Guidelines']).slice(0,3).join(' · ')}
            </span>
          </div>
        </div>
      )}
    </div>
  )
}
