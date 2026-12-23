import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Search, BookOpen } from "lucide-react";
import { knowledgeApi, recommendationsApi } from "../api/services";

export function KnowledgeCenterPage() {
  const [search, setSearch] = useState("");

  const { data: kbData } = useQuery({
    queryKey: ["disease-kb", search],
    queryFn: () => recommendationsApi.knowledgeBase(search),
  });
  const { data: articlesData } = useQuery({
    queryKey: ["knowledge-articles", search],
    queryFn: () => knowledgeApi.articles(search ? { search } : undefined),
  });
  const { data: faqsData } = useQuery({
    queryKey: ["knowledge-faqs"],
    queryFn: knowledgeApi.faqs,
  });

  const kb = kbData?.results || kbData || [];
  const articles = articlesData?.results || articlesData || [];
  const faqs = faqsData?.results || faqsData || [];

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold">Agricultural Knowledge Center</h1>
          <p className="text-sm text-[#5A6658]">
            Search plant diseases, symptoms, preventive IPM practices, and seasonal cultivation guides.
          </p>
        </div>
        <div className="relative w-full sm:w-72">
          <Search className="w-4 h-4 absolute left-3 top-2.5 text-[#5A6658]" />
          <input
            className="input-field pl-9"
            placeholder="Search crops, diseases, symptoms..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </div>
      </div>

      {/* Disease Knowledge Base */}
      <div className="space-y-3">
        <h2 className="text-base font-semibold">Disease Reference Library</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {kb.map((item: any) => (
            <div key={item.id} className="card p-5 space-y-2">
              <div className="flex justify-between items-start">
                <div>
                  <h3 className="font-semibold text-[#1F2A1E]">{item.disease_name}</h3>
                  <p className="text-xs italic text-[#5A6658]">{item.scientific_name}</p>
                </div>
                <span className="text-xs px-2 py-0.5 rounded bg-[#EBF3EC] text-[#25572F]">
                  {(item.affected_crops || []).join(", ")}
                </span>
              </div>
              <p className="text-xs text-[#3B4739]"><strong>Symptoms:</strong> {item.symptoms}</p>
              <p className="text-xs text-[#3B4739]"><strong>Preventive IPM:</strong> {item.ipm_recommendations}</p>
            </div>
          ))}
        </div>
      </div>

      {/* Articles */}
      <div className="space-y-3">
        <h2 className="text-base font-semibold flex items-center gap-2">
          <BookOpen className="w-4 h-4 text-[#2F6B3B]" /> Cultivation & Weather Guides
        </h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {articles.map((art: any) => (
            <div key={art.id} className="card p-5 space-y-2">
              <div className="text-xs text-[#2F6B3B] font-medium uppercase">
                {art.category?.replace(/_/g, " ")} · {art.crop_name}
              </div>
              <h3 className="font-semibold">{art.title}</h3>
              <p className="text-xs text-[#5A6658]">{art.summary}</p>
              <p className="text-xs text-[#2A3729] pt-1">{art.content}</p>
            </div>
          ))}
        </div>
      </div>

      {/* FAQs */}
      <div className="card p-5 space-y-3">
        <h2 className="text-base font-semibold">Frequently Asked Questions</h2>
        <div className="divide-y divide-[#E3DFD3]">
          {faqs.map((faq: any) => (
            <div key={faq.id} className="py-3">
              <div className="font-medium text-sm">{faq.question}</div>
              <p className="text-xs text-[#5A6658] mt-1">{faq.answer}</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
