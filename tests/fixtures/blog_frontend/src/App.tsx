import { Route, Routes } from "react-router-dom";

export function App() {
  return (
    <Routes>
      <Route path="/posts" element={<PostsPage />} />
      <Route path="/archive" element={<ArchivePage />} />
    </Routes>
  );
}
