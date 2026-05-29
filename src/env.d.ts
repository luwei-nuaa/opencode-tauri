/// <reference types="vite/client" />

declare module '*.vue' {
  import type { DefineComponent } from 'vue'
  const component: DefineComponent<{}, {}, any>
  export default component
}

declare namespace __TAURI__ {
  function invoke(cmd: string, args?: Record<string, any>): Promise<any>
}
