// firebaseConfig.js
import { initializeApp } from "firebase/app";
import { getAuth } from "firebase/auth";

// Your Firebase configuration
const firebaseConfig = {
  apiKey: "AIzaSyDoLi0x41NYhgJIHH219mYUCHG8eFOhPbQ",
  authDomain: "papertradingapp-7dba4.firebaseapp.com",
  projectId: "papertradingapp-7dba4",
  storageBucket: "papertradingapp-7dba4.firebasestorage.app",
  messagingSenderId: "820585195828",
  appId: "1:820585195828:web:df21f2122715bf9c0f5d61",
  measurementId: "G-L7VCFCL9N7"
};

// Initialize Firebase
const app = initializeApp(firebaseConfig);

// Export Firebase authentication
export const auth = getAuth(app);
