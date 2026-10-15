import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
export default defineConfig({plugins:[react],server:{watch:{ignored:['**/qa/results/**','**/testcases/**','**/submission/**','**/.work/**','**/media/**','**/docs/assets/**']}}});
