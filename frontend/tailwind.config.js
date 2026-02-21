/** @type {import('tailwindcss').Config} */
export default {
  // 여기서 지정한 경로의 파일들(.vue 등)에서 Tailwind 글자를 찾아내서 CSS로 바꿉니다.
  content: [
    "./index.html",
    "./src/**/*.{vue,js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      // 혹시 몰라 아연(zinc) 색상을 명시적으로 확장해둡니다.
      colors: {
        zinc: {
          50: '#fafafa',
          100: '#f4f4f5',
          200: '#e4e4e7',
          300: '#d4d4d8',
          400: '#a1a1aa',
          500: '#71717a',
          600: '#52525b',
          700: '#3f3f46',
          800: '#27272a',
          900: '#18181b',
        }
      }
    },
  },
  plugins: [],
}