import { useState } from 'react';
import SurveyContainer from './components/Survey/SurveyContainer';
import CollectPage from './components/Admin/CollectPage';

type Page = 'survey' | 'admin';

function App() {
  const [page, setPage] = useState<Page>('survey');

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-blue-50">
      {/* Header */}
      <header className="text-center pt-10 pb-4 px-4">
        <h1
          className="text-4xl font-bold text-slate-800 mb-2 cursor-pointer"
          onClick={() => setPage('survey')}
        >
          Travel Mate
        </h1>
        <p className="text-slate-500 text-lg">
          나에게 딱 맞는 여행지를 찾아보세요
        </p>
        <div className="mt-4 flex justify-center gap-3">
          <button
            onClick={() => setPage('survey')}
            className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors
              ${page === 'survey'
                ? 'bg-blue-500 text-white'
                : 'bg-white text-slate-600 hover:bg-slate-100 border border-slate-200'}`}
          >
            설문 추천
          </button>
          <button
            onClick={() => setPage('admin')}
            className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors
              ${page === 'admin'
                ? 'bg-blue-500 text-white'
                : 'bg-white text-slate-600 hover:bg-slate-100 border border-slate-200'}`}
          >
            데이터 관리
          </button>
        </div>
      </header>

      {/* Main content */}
      <main>
        {page === 'survey' && <SurveyContainer />}
        {page === 'admin' && <CollectPage onBack={() => setPage('survey')} />}
      </main>

      {/* Footer */}
      <footer className="text-center py-8 text-sm text-slate-400">
        Powered by Apify + FastAPI
      </footer>
    </div>
  );
}

export default App;
