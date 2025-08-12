import { Outlet } from "react-router-dom";
import Sidebar from "./components/Sidebar";

export default function App() {
  return (
    <div className="min-h-screen bg-gray-950 text-white flex">
      <Sidebar />
      <div className="flex-1 flex flex-col items-center justify-start overflow-auto">
        <div className="w-full max-w-7xl">
          <Outlet />
        </div>
      </div>
    </div>
  );
}
