import { Link } from "react-router-dom";

function Unauthorized() {
  return (
    <main className="flex min-h-screen items-center justify-center bg-[#F4F7FA] px-6 text-center text-[#172B3A]">
      <div>
        <p className="text-sm font-semibold uppercase tracking-[0.2em] text-emerald-700">Access denied</p>
        <h1 className="mt-3 text-3xl font-bold">You are not authorized to view this page.</h1>
        <Link
          to="/"
          className="mt-6 inline-flex rounded-lg bg-emerald-600 px-5 py-3 font-semibold text-white transition hover:bg-emerald-700"
        >
          Return home
        </Link>
      </div>
    </main>
  );
}

export default Unauthorized;
