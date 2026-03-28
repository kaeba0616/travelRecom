import { useState, useEffect, useCallback } from 'react';
import type { CountryInfo } from '../../api/client';
import { fetchAvailableCountries, startCollection, checkCollectionStatus } from '../../api/client';

interface CollectPageProps {
  onBack: () => void;
}

const REGION_ORDER = ['East Asia', 'Southeast Asia', 'Europe', 'North America', 'Oceania', 'Pacific'];

export default function CollectPage({ onBack }: CollectPageProps) {
  const [countries, setCountries] = useState<CountryInfo[]>([]);
  const [collecting, setCollecting] = useState<Record<string, string>>({});
  const [error, setError] = useState<string | null>(null);

  const loadCountries = useCallback(async () => {
    try {
      const data = await fetchAvailableCountries();
      setCountries(data);
    } catch {
      setError('나라 목록을 불러오지 못했습니다.');
    }
  }, []);

  useEffect(() => { loadCountries(); }, [loadCountries]);

  const handleCollect = async (key: string) => {
    setCollecting(prev => ({ ...prev, [key]: '수집 시작 중...' }));
    setError(null);

    try {
      await startCollection(key);
      // Poll for status
      const poll = setInterval(async () => {
        const status = await checkCollectionStatus(key);
        setCollecting(prev => ({ ...prev, [key]: status.message || status.status }));

        if (status.status === 'done' || status.status === 'error') {
          clearInterval(poll);
          if (status.status === 'done') {
            setCollecting(prev => {
              const next = { ...prev };
              delete next[key];
              return next;
            });
            loadCountries(); // Refresh list
          }
        }
      }, 2000);
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : '수집 시작 실패';
      setCollecting(prev => {
        const next = { ...prev };
        delete next[key];
        return next;
      });
      setError(msg);
    }
  };

  // Group by region
  const grouped = REGION_ORDER.map(region => ({
    region,
    countries: countries.filter(c => c.region === region),
  })).filter(g => g.countries.length > 0);

  return (
    <div className="max-w-3xl mx-auto px-4 py-8">
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-3xl font-bold text-slate-800">데이터 관리</h1>
          <p className="text-slate-500 mt-1">나라를 선택하면 Apify에서 실시간으로 데이터를 수집합니다</p>
        </div>
        <button
          onClick={onBack}
          className="px-4 py-2 rounded-lg text-slate-600 bg-slate-100 hover:bg-slate-200 transition-colors"
        >
          설문으로 돌아가기
        </button>
      </div>

      {error && (
        <div className="bg-red-50 text-red-600 px-4 py-3 rounded-lg mb-6">{error}</div>
      )}

      {grouped.map(({ region, countries: regionCountries }) => (
        <div key={region} className="mb-8">
          <h2 className="text-lg font-semibold text-slate-700 mb-3 border-b border-slate-200 pb-2">
            {region}
          </h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            {regionCountries.map(country => {
              const isCollecting = !!collecting[country.key];
              return (
                <div
                  key={country.key}
                  className="flex items-center justify-between p-4 bg-white rounded-xl border border-slate-200"
                >
                  <div>
                    <div className="font-medium text-slate-800">
                      {country.name_ko}
                      <span className="text-slate-400 text-sm ml-2">{country.name}</span>
                    </div>
                    <div className="text-xs text-slate-500 mt-1">
                      {country.major_cities.join(', ')}
                    </div>
                  </div>

                  <div className="ml-4 flex-shrink-0">
                    {isCollecting ? (
                      <div className="flex items-center gap-2">
                        <div className="w-4 h-4 border-2 border-blue-200 border-t-blue-500 rounded-full animate-spin" />
                        <span className="text-xs text-blue-600 max-w-[120px] truncate">
                          {collecting[country.key]}
                        </span>
                      </div>
                    ) : country.collected ? (
                      <div className="flex items-center gap-2">
                        <span className="text-green-500 text-sm font-medium">수집됨</span>
                        <button
                          onClick={() => handleCollect(country.key)}
                          className="text-xs text-slate-400 hover:text-slate-600 underline"
                        >
                          재수집
                        </button>
                      </div>
                    ) : (
                      <button
                        onClick={() => handleCollect(country.key)}
                        className="px-4 py-1.5 rounded-lg text-sm font-medium text-white bg-blue-500 hover:bg-blue-600 transition-colors"
                      >
                        수집
                      </button>
                    )}
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      ))}

      {countries.length === 0 && !error && (
        <p className="text-center text-slate-400 py-12">로딩 중...</p>
      )}
    </div>
  );
}
