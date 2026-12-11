import { createRoot } from 'react-dom/client'
import App from './App'
import './styles.css'
import { sim } from './sim/sim'
import { installDriveApi } from './api/driveApi'

installDriveApi(sim)
createRoot(document.getElementById('root')!).render(<App />)
