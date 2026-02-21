import { initializeApp } from "firebase/app";
// 1. setPersistence와 browserSessionPersistence를 추가로 불러옵니다.
import { getAuth, setPersistence, browserSessionPersistence } from "firebase/auth";

// 아까 복사한 본인의 firebaseConfig로 교체하세요!
const firebaseConfig = {
  apiKey: "AIzaSyBVdX_2Da5f6e5gIksOGzpx7kT8qHCH7lA",
  authDomain: "vue-project-4a781.firebaseapp.com",
  projectId: "vue-project-4a781",
  storageBucket: "vue-project-4a781.firebasestorage.app",
  messagingSenderId: "394310842802",
  appId: "1:394310842802:web:db903212c9fc41a673ccab",
  measurementId: "G-G6KQ83FS9N"
};

const app = initializeApp(firebaseConfig);
export const auth = getAuth(app);

setPersistence(auth, browserSessionPersistence)
  .then(() => {
    console.log("Firebase 세션 유지 모드 설정 완료");
  })
  .catch((error) => {
    console.error("세션 설정 에러:", error);
  });