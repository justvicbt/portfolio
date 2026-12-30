import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { App } from './App.tsx'
import { poser } from './langue.ts'
import { fr } from './langues/fr.ts'
import './style.css'

poser(fr)
createRoot(document.getElementById('racine')!).render(<StrictMode><App /></StrictMode>)
