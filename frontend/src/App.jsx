import React, { useState, useEffect, useRef } from 'react';
import { Check, FileText, Mic, Video, Play, Bot, Download, Loader, Settings } from 'lucide-react';
import './App.css';

const API_BASE = "http://192.168.12.125:8000/api/v1";
const OUTPUT_BASE = "http://192.168.12.125:8000/output";
const MEDIA_BASE = "http://192.168.12.125:8000/media";

function App() {
  const [projectId, setProjectId] = useState(null);
  const [projectState, setProjectState] = useState(null);
  const [loading, setLoading] = useState(false);
  const [activeTab, setActiveTab] = useState("input");
  
  const [content, setContent] = useState("Magnets have two poles...");
  const [idea, setIdea] = useState("Draw a bar magnet...");
  
  // Feedback states
  const [targetSegment, setTargetSegment] = useState(1);
  const [feedback, setFeedback] = useState("");
  const [videoTimestamp, setVideoTimestamp] = useState("");
  
  // Sub-tab states
  const [activeAudioSeg, setActiveAudioSeg] = useState(1);
  const [activeVideoSeg, setActiveVideoSeg] = useState(1);

  const chatEndRef = useRef(null);

  useEffect(() => {
    if (chatEndRef.current) chatEndRef.current.scrollIntoView({ behavior: 'smooth' });
  }, [projectState?.segments, activeTab]);

  const startProject = async () => {
    setLoading(true);
    try {
      const res = await fetch(`${API_BASE}/projects`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ content, idea })
      });
      const data = await res.json();
      setProjectId(data.project_id);
      setActiveTab("script");
    } catch (err) {
      alert("Failed to connect.");
      setLoading(false);
    }
  };

  useEffect(() => {
    let interval;
    if (projectId && projectState?.current_stage !== "done") {
      interval = setInterval(async () => {
        try {
          const res = await fetch(`${API_BASE}/projects/${projectId}`);
          if (res.ok) {
            const data = await res.json();
            setProjectState(data);
            setLoading(false);
          }
        } catch (err) {}
      }, 1000); // Poll every 1 second
    }
    return () => clearInterval(interval);
  }, [projectId, projectState]);

  const runChanges = async (stage) => {
    if (!feedback) return alert("Please enter feedback.");
    setLoading(true);
    
    let finalFeedback = feedback;
    if (stage === "video" && videoTimestamp) {
      finalFeedback = `[At timestamp ${videoTimestamp}]: ${feedback}`;
    }

    await fetch(`${API_BASE}/projects/${projectId}/review`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ stage, approved: false, segment_id: targetSegment, feedback: finalFeedback })
    });
    setFeedback("");
    setVideoTimestamp("");
  };

  const approveAll = async (stage) => {
    setLoading(true);
    await fetch(`${API_BASE}/projects/${projectId}/review`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ stage, approved: true, segment_id: null }) 
    });
    
    if (stage === "script") setActiveTab("audio");
    if (stage === "audio") setActiveTab("video");
    if (stage === "video") setActiveTab("final");
  };

  const getMediaUrl = (segmentId, type) => {
    const ext = type === "audio" ? "wav" : "mp4";
    return `${MEDIA_BASE}/${projectId}_seg_${segmentId}.${ext}`;
  };

  if (!projectState) {
    return (
      <div className="setup-container">
        <div className="setup-box">
          <div className="bot-header"><Bot size={32} color="#4CAF50" /><h2>AI Video Generator</h2></div>
          <label>Content</label>
          <textarea value={content} onChange={e => setContent(e.target.value)} rows="4" />
          <label>Idea</label>
          <textarea value={idea} onChange={e => setIdea(e.target.value)} rows="4" />
          <button className="btn-primary" onClick={startProject} disabled={loading}>
            {loading ? "Starting..." : "🚀 Generate"}
          </button>
        </div>
      </div>
    );
  }

  const { segments, current_stage } = projectState;
  const allAudioReady = segments.length > 0 && segments.every(s => s.audio_path);
  const allVideoReady = segments.length > 0 && segments.every(s => s.video_path);

  const currentAudioSegObj = segments.find(s => s.segment_id === activeAudioSeg);
  const currentVideoSegObj = segments.find(s => s.segment_id === activeVideoSeg);

  const finalVideoUrl = `${OUTPUT_BASE}/${projectId}.mp4`;

  return (
    <div className="chat-layout">
      {loading && (
        <div className="loading-overlay">
          <Loader className="spin" size={48} color="#4CAF50" />
          <h2>Processing... Please wait.</h2>
        </div>
      )}

      <div className="top-nav">
        <div className="nav-brand"><Bot size={24} color="#4CAF50" /> <span>AI Studio</span></div>
        <div className="tabs">
          <button className={activeTab === "input" ? "active" : ""} onClick={() => setActiveTab("input")} disabled={segments.length > 0}><Settings size={18} /> Input</button>
          <button className={activeTab === "script" ? "active" : ""} onClick={() => setActiveTab("script")}><FileText size={18} /> Scripts</button>
          <button className={activeTab === "audio" ? "active" : ""} onClick={() => setActiveTab("audio")} disabled={current_stage === "script_review"}><Mic size={18} /> Audio</button>
          <button className={activeTab === "video" ? "active" : ""} onClick={() => setActiveTab("video")} disabled={current_stage === "script_review" || current_stage === "audio_review"}><Video size={18} /> Videos</button>
          <button className={activeTab === "final" ? "active" : ""} onClick={() => setActiveTab("final")} disabled={current_stage !== "done"}><Play size={18} /> Final</button>
        </div>
        <div className="status-badge">Status: {current_stage.replace(/_/g, " ").toUpperCase()}</div>
      </div>

      <div className="chat-window">
        
        {activeTab === "script" && segments.map(seg => (
          <div key={seg.segment_id} className="chat-row bot-row">
            <div className="avatar"><Bot size={20} /></div>
            <div className={`chat-bubble bot ${seg.script_approved ? "approved" : ""}`}>
              <div className="bubble-header"><strong>Segment {seg.segment_id}</strong> <span className="badge">{seg.label}</span></div>
              <p><strong>Narration:</strong> {seg.narration}</p>
              <p><strong>Visual:</strong> {seg.visual_desc}</p>
            </div>
          </div>
        ))}

        {activeTab === "audio" && (
          <>
            <div className="sub-tabs">
              {segments.map(seg => (
                <button 
                  key={seg.segment_id} 
                  className={activeAudioSeg === seg.segment_id ? "active" : ""}
                  onClick={() => setActiveAudioSeg(seg.segment_id)}
                >
                  Audio {seg.segment_id}
                </button>
              ))}
            </div>
            
            {currentAudioSegObj && (
              <div className="chat-row bot-row">
                <div className="avatar"><Mic size={20} /></div>
                <div className="chat-bubble bot">
                  <strong>Segment {currentAudioSegObj.segment_id} Audio</strong>
                  {currentAudioSegObj.audio_path ? (
                    <audio 
                      key={`${currentAudioSegObj.audio_path}-${currentAudioSegObj.narration}`}
                      controls 
                      crossOrigin="anonymous"
                      src={getMediaUrl(currentAudioSegObj.segment_id, "audio")} 
                      style={{ width: '100%', marginTop: '15px' }}
                    />
                  ) : (
                    <p className="generating-text"><Loader className="spin" size={16}/> Generating Audio...</p>
                  )}
                </div>
              </div>
            )}
          </>
        )}

        {activeTab === "video" && (
          <>
            <div className="sub-tabs">
              {segments.map(seg => (
                <button 
                  key={seg.segment_id} 
                  className={activeVideoSeg === seg.segment_id ? "active" : ""}
                  onClick={() => setActiveVideoSeg(seg.segment_id)}
                >
                  Video {seg.segment_id}
                </button>
              ))}
            </div>
            
            {currentVideoSegObj && (
              <div className="chat-row bot-row">
                <div className="avatar"><Video size={20} /></div>
                <div className="chat-bubble bot">
                  <strong>Segment {currentVideoSegObj.segment_id} Video</strong>
                  {currentVideoSegObj.video_path ? (
                    <video 
                      key={`${currentVideoSegObj.video_path}-${currentVideoSegObj.manim_code?.substring(0, 10)}`}
                      controls 
                      crossOrigin="anonymous"
                      src={getMediaUrl(currentVideoSegObj.segment_id, "video")} 
                      preload="metadata"
                      style={{ width: '100%', marginTop: '15px', borderRadius: '8px', background: '#000' }}
                    />
                  ) : (
                    <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginTop: '15px', color: '#4CAF50' }}>
                      <Loader className="spin" size={24} />
                      <strong>Rendering Manim Video in Docker...</strong>
                    </div>
                  )}
                </div>
              </div>
            )}
          </>
        )}

        {activeTab === "final" && (
          <div className="chat-row bot-row">
            <div className="avatar"><Play size={20} /></div>
            <div className="chat-bubble bot final-video-bubble">
              <h2>🎉 Final Video</h2>
              {current_stage === "done" ? (
                <>
                  <video 
                    key={`final-${finalVideoUrl}`}
                    controls 
                    autoPlay 
                    crossOrigin="anonymous"
                    src={finalVideoUrl} 
                    style={{ width: '100%', borderRadius: '8px' }} 
                  />
                  <a href={finalVideoUrl} download className="btn-download"><Download size={18} /> Download</a>
                </>
              ) : <p className="generating-text"><Loader className="spin" size={16}/> Merging audio and video...</p>}
            </div>
          </div>
        )}
        <div ref={chatEndRef} />
      </div>

      {current_stage !== "done" && activeTab !== "input" && activeTab !== "final" && (
        <div className="global-feedback-container">
          <h3>Review & Feedback for {activeTab.toUpperCase()}</h3>
          
          <div className="feedback-row">
            <select value={targetSegment} onChange={(e) => setTargetSegment(parseInt(e.target.value))}>
              {segments.map(seg => <option key={seg.segment_id} value={seg.segment_id}>Segment {seg.segment_id}</option>)}
            </select>
            
            {activeTab === "video" && (
              <input 
                type="text" 
                placeholder="Timestamp (e.g., 0:03)" 
                value={videoTimestamp} 
                onChange={e => setVideoTimestamp(e.target.value)} 
                className="time-input" 
              />
            )}
            
            <input 
              placeholder={`Feedback for ${activeTab}...`} 
              value={feedback} 
              onChange={e => setFeedback(e.target.value)} 
            />
            
            <button className="btn-secondary" onClick={() => runChanges(activeTab)} disabled={!feedback}>
              Run Changes
            </button>
            
            <button 
              className="btn-approve" 
              onClick={() => approveAll(activeTab)}
              disabled={
                (activeTab === "audio" && !allAudioReady) || 
                (activeTab === "video" && !allVideoReady)
              }
            >
              {activeTab === "audio" && !allAudioReady ? (
                <><Loader className="spin" size={16}/> Processing Audio...</>
              ) : activeTab === "video" && !allVideoReady ? (
                <><Loader className="spin" size={16}/> Rendering Video...</>
              ) : (
                <><Check size={16} /> Approve All {activeTab.toUpperCase()}</>
              )}
            </button>
          </div>
        </div>
      )}
    </div>
  );
}

export default App;