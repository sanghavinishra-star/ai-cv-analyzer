/**
 * TalentPulse AI - Main Frontend Controller
 * Manages tab switching, resume upload, sample loading, analysis execution, and dashboard rendering.
 */

class TalentPulseApp {
    constructor() {
        this.currentTab = 'analyzer';
        this.uploadedFile = null;
        this.analysisResult = null;
        this.samplesData = null;
        this.init();
    }

    async init() {
        this.bindTabNavigation();
        this.bindUploadEvents();
        this.bindActionButtons();
        await this.loadSamples();
    }

    bindTabNavigation() {
        const tabButtons = document.querySelectorAll('.tab-btn');
        tabButtons.forEach(btn => {
            btn.addEventListener('click', (e) => {
                const targetTab = btn.getAttribute('data-tab');
                this.switchTab(targetTab);
            });
        });
    }

    switchTab(tabId) {
        this.currentTab = tabId;

        // Update button states
        document.querySelectorAll('.tab-btn').forEach(b => {
            const isActive = b.getAttribute('data-tab') === tabId;
            b.classList.toggle('text-white', isActive);
            b.classList.toggle('border-indigo-500', isActive);
            b.classList.toggle('bg-indigo-600/10', isActive);
            b.classList.toggle('text-slate-400', !isActive);
            b.classList.toggle('border-transparent', !isActive);
        });

        // Update tab pane visibility
        document.querySelectorAll('.tab-pane').forEach(pane => {
            pane.classList.toggle('hidden', pane.id !== `tab-${tabId}`);
        });

        window.scrollTo({ top: 0, behavior: 'smooth' });
    }

    bindUploadEvents() {
        const dropZone = document.getElementById('drop-zone');
        const fileInput = document.getElementById('file-input');
        const modeFileBtn = document.getElementById('mode-file-btn');
        const modeTextBtn = document.getElementById('mode-text-btn');
        const fileContainer = document.getElementById('upload-file-container');
        const textContainer = document.getElementById('paste-text-container');

        if (modeFileBtn && modeTextBtn) {
            modeFileBtn.addEventListener('click', () => {
                modeFileBtn.classList.add('bg-indigo-600', 'text-white');
                modeFileBtn.classList.remove('bg-slate-800', 'text-slate-400');
                modeTextBtn.classList.add('bg-slate-800', 'text-slate-400');
                modeTextBtn.classList.remove('bg-indigo-600', 'text-white');
                fileContainer.classList.remove('hidden');
                textContainer.classList.add('hidden');
            });

            modeTextBtn.addEventListener('click', () => {
                modeTextBtn.classList.add('bg-indigo-600', 'text-white');
                modeTextBtn.classList.remove('bg-slate-800', 'text-slate-400');
                modeFileBtn.classList.add('bg-slate-800', 'text-slate-400');
                modeFileBtn.classList.remove('bg-indigo-600', 'text-white');
                textContainer.classList.remove('hidden');
                fileContainer.classList.add('hidden');
            });
        }

        if (dropZone && fileInput) {
            dropZone.addEventListener('click', () => fileInput.click());

            dropZone.addEventListener('dragover', (e) => {
                e.preventDefault();
                dropZone.classList.add('border-indigo-400', 'bg-indigo-950/20');
            });

            dropZone.addEventListener('dragleave', () => {
                dropZone.classList.remove('border-indigo-400', 'bg-indigo-950/20');
            });

            dropZone.addEventListener('drop', (e) => {
                e.preventDefault();
                dropZone.classList.remove('border-indigo-400', 'bg-indigo-950/20');
                if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
                    this.handleFileSelected(e.dataTransfer.files[0]);
                }
            });

            fileInput.addEventListener('change', (e) => {
                if (e.target.files && e.target.files.length > 0) {
                    this.handleFileSelected(e.target.files[0]);
                }
            });
        }
    }

    handleFileSelected(file) {
        this.uploadedFile = file;
        const fileInfo = document.getElementById('selected-file-info');
        const fileNameEl = document.getElementById('selected-file-name');
        const fileSizeEl = document.getElementById('selected-file-size');

        if (fileInfo && fileNameEl && fileSizeEl) {
            fileNameEl.textContent = file.name;
            const sizeKb = (file.size / 1024).toFixed(1);
            fileSizeEl.textContent = `${sizeKb} KB (${file.type || 'Document'})`;
            fileInfo.classList.remove('hidden');
        }
    }

    bindActionButtons() {
        const analyzeBtn = document.getElementById('btn-run-analysis');
        if (analyzeBtn) {
            analyzeBtn.addEventListener('click', () => this.runAnalysis());
        }

        const printBtn = document.getElementById('btn-print-report');
        if (printBtn) {
            printBtn.addEventListener('click', () => window.print());
        }

        const clearBtn = document.getElementById('btn-clear-file');
        if (clearBtn) {
            clearBtn.addEventListener('click', (e) => {
                e.stopPropagation();
                this.uploadedFile = null;
                const fileInput = document.getElementById('file-input');
                if (fileInput) fileInput.value = '';
                document.getElementById('selected-file-info')?.classList.add('hidden');
            });
        }
    }

    async loadSamples() {
        try {
            const res = await fetch('/api/v1/samples');
            if (!res.ok) return;
            this.samplesData = await res.json();
            this.renderSampleButtons();
        } catch (err) {
            console.warn('Could not load samples:', err);
        }
    }

    renderSampleButtons() {
        // Job preset selector
        const jobSelect = document.getElementById('job-preset-select');
        if (jobSelect && this.samplesData.jobs) {
            jobSelect.innerHTML = `<option value="">-- Choose Target Job Role Preset --</option>` +
                this.samplesData.jobs.map((j, idx) => `
                    <option value="${idx}">${j.title} (${j.department})</option>
                `).join('');

            jobSelect.addEventListener('change', (e) => {
                const idx = e.target.value;
                const jdTextarea = document.getElementById('job-description-input');
                if (idx !== "" && this.samplesData.jobs[idx] && jdTextarea) {
                    jdTextarea.value = this.samplesData.jobs[idx].description;
                }
            });

            // Set default job preset
            if (this.samplesData.jobs.length > 0) {
                jobSelect.value = "0";
                const jdTextarea = document.getElementById('job-description-input');
                if (jdTextarea) jdTextarea.value = this.samplesData.jobs[0].description;
            }
        }

        // Quick sample resume buttons
        const sampleSeniorBtn = document.getElementById('btn-sample-senior');
        const sampleStuffedBtn = document.getElementById('btn-sample-stuffed');
        const sampleJuniorBtn = document.getElementById('btn-sample-junior');

        const pasteArea = document.getElementById('resume-text-input');
        const modeTextBtn = document.getElementById('mode-text-btn');

        const loadResume = (key, jobIdx = 0) => {
            if (!this.samplesData || !this.samplesData.resumes[key]) return;
            if (modeTextBtn) modeTextBtn.click();
            if (pasteArea) pasteArea.value = this.samplesData.resumes[key];
            if (jobSelect && this.samplesData.jobs[jobIdx]) {
                jobSelect.value = String(jobIdx);
                const jdTextarea = document.getElementById('job-description-input');
                if (jdTextarea) jdTextarea.value = this.samplesData.jobs[jobIdx].description;
            }
        };

        if (sampleSeniorBtn) sampleSeniorBtn.addEventListener('click', () => loadResume('senior_fullstack', 0));
        if (sampleStuffedBtn) sampleStuffedBtn.addEventListener('click', () => loadResume('keyword_stuffed', 0));
        if (sampleJuniorBtn) sampleJuniorBtn.addEventListener('click', () => loadResume('junior_dev', 0));
    }

    async runAnalysis() {
        const jdInput = document.getElementById('job-description-input');
        const resumeTextInput = document.getElementById('resume-text-input');
        const jobDescription = jdInput ? jdInput.value.trim() : '';

        if (!jobDescription || jobDescription.length < 15) {
            alert('Please provide or select a target Job Description.');
            jdInput?.focus();
            return;
        }

        const isTextMode = !document.getElementById('paste-text-container')?.classList.contains('hidden');
        const pastedText = resumeTextInput ? resumeTextInput.value.trim() : '';

        if (isTextMode && (!pastedText || pastedText.length < 30)) {
            alert('Please paste candidate resume text or switch to document upload.');
            resumeTextInput?.focus();
            return;
        }

        if (!isTextMode && !this.uploadedFile) {
            alert('Please upload a resume file (PDF, DOCX, TXT) or paste resume text.');
            return;
        }

        // Show loading state
        this.showLoading(true);

        const formData = new FormData();
        formData.append('job_description', jobDescription);

        if (!isTextMode && this.uploadedFile) {
            formData.append('file', this.uploadedFile);
        } else {
            formData.append('resume_text', pastedText);
        }

        try {
            const response = await fetch('/api/v1/analyze', {
                method: 'POST',
                body: formData
            });

            if (!response.ok) {
                const errData = await response.json().catch(() => ({}));
                throw new Error(errData.detail || 'Analysis failed. Status ' + response.status);
            }

            const data = await response.json();
            this.analysisResult = data;

            // Render all dashboard sections
            this.renderDashboard(data);

            // Reveal results container
            document.getElementById('analysis-results-section')?.classList.remove('hidden');

            // Scroll down to results smoothly
            document.getElementById('analysis-results-section')?.scrollIntoView({ behavior: 'smooth' });

        } catch (err) {
            console.error('Analysis error:', err);
            alert(`Error during analysis: ${err.message}`);
        } finally {
            this.showLoading(false);
        }
    }

    showLoading(show) {
        const overlay = document.getElementById('loading-overlay');
        const analyzeBtn = document.getElementById('btn-run-analysis');
        if (overlay) overlay.classList.toggle('hidden', !show);
        if (analyzeBtn) {
            analyzeBtn.disabled = show;
            analyzeBtn.innerHTML = show 
                ? `<svg class="animate-spin -ml-1 mr-2 h-4 w-4 text-white inline-block" fill="none" viewBox="0 0 24 24"><circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle><path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path></svg> Analyzing Resume AST...`
                : `<svg class="w-4 h-4 mr-2 inline-block text-cyan-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"></path></svg> Run Deep AI Audit`;
        }
    }

    renderDashboard(data) {
        this.renderOverviewScores(data);
        this.renderContactCard(data.contact, data.parsed_summary);
        this.renderSkillsMatrix(data.skills_analysis);
        this.renderAnomalies(data.anomalies);
        this.renderBulletOptimizations(data.bullet_optimizations);
        this.renderInterviewQuestions(data.interview_prep);
    }

    renderOverviewScores(data) {
        const score = data.ats_scores.overall_score;
        const grade = data.ats_scores.letter_grade;

        // Animate circular SVG gauge
        const circleMeter = document.getElementById('score-circle');
        const scoreValEl = document.getElementById('ats-score-display');
        const gradeBadge = document.getElementById('ats-grade-badge');
        const assessmentEl = document.getElementById('ats-summary-assessment');

        if (circleMeter) {
            const circumference = 2 * Math.PI * 52; // r=52 -> ~326.7
            const offset = circumference - (score / 100) * circumference;
            circleMeter.style.strokeDashoffset = offset;

            // Colorize circle based on score
            if (score >= 80) circleMeter.style.stroke = '#10b981'; // Emerald
            else if (score >= 70) circleMeter.style.stroke = '#6366f1'; // Indigo
            else if (score >= 55) circleMeter.style.stroke = '#f59e0b'; // Amber
            else circleMeter.style.stroke = '#f43f5e'; // Rose
        }

        if (scoreValEl) scoreValEl.textContent = score;

        if (gradeBadge) {
            gradeBadge.textContent = `Grade: ${grade}`;
            gradeBadge.className = `px-3 py-1 rounded-full text-xs font-bold border ${
                score >= 80 ? 'bg-emerald-950 text-emerald-300 border-emerald-800' :
                score >= 70 ? 'bg-indigo-950 text-indigo-300 border-indigo-800' :
                score >= 55 ? 'bg-amber-950 text-amber-300 border-amber-800' :
                'bg-rose-950 text-rose-300 border-rose-800'
            }`;
        }

        if (assessmentEl) assessmentEl.textContent = data.ats_scores.summary_assessment;

        // Render Category Progress Bars
        const cat = data.ats_scores.category_scores;
        this.updateCategoryBar('bar-skills', 'val-skills', cat.skills_coverage?.score, cat.skills_coverage?.feedback);
        this.updateCategoryBar('bar-semantic', 'val-semantic', cat.semantic_relevance?.score, cat.semantic_relevance?.feedback);
        this.updateCategoryBar('bar-impact', 'val-impact', cat.quantifiable_impact?.score, cat.quantifiable_impact?.feedback);
        this.updateCategoryBar('bar-experience', 'val-experience', cat.experience_alignment?.score, cat.experience_alignment?.feedback);
        this.updateCategoryBar('bar-format', 'val-format', cat.ats_format_readability?.score, cat.ats_format_readability?.feedback);

        // Strengths & Critical Improvements
        const strengthsList = document.getElementById('strengths-list');
        const improvementsList = document.getElementById('improvements-list');

        if (strengthsList) {
            strengthsList.innerHTML = (data.ats_scores.strengths || []).map(s => `
                <li class="flex items-start text-xs text-emerald-300">
                    <svg class="w-4 h-4 mr-2 text-emerald-400 shrink-0 mt-0.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7"></path></svg>
                    <span>${s}</span>
                </li>
            `).join('');
        }

        if (improvementsList) {
            improvementsList.innerHTML = (data.ats_scores.critical_improvements || []).map(i => `
                <li class="flex items-start text-xs text-rose-300">
                    <svg class="w-4 h-4 mr-2 text-rose-400 shrink-0 mt-0.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"></path></svg>
                    <span>${i}</span>
                </li>
            `).join('');
        }
    }

    updateCategoryBar(barId, valId, score, feedback) {
        const bar = document.getElementById(barId);
        const val = document.getElementById(valId);
        if (bar && val && score !== undefined) {
            bar.style.width = `${Math.min(100, Math.max(5, score))}%`;
            val.textContent = `${Math.round(score)}%`;
            if (bar.nextElementSibling && feedback) {
                bar.nextElementSibling.textContent = feedback;
            }
        }
    }

    renderContactCard(contact, summary) {
        const nameEl = document.getElementById('contact-name');
        const emailEl = document.getElementById('contact-email');
        const phoneEl = document.getElementById('contact-phone');
        const githubEl = document.getElementById('contact-github');
        const linkedinEl = document.getElementById('contact-linkedin');
        const statsEl = document.getElementById('doc-summary-stats');

        if (nameEl) nameEl.textContent = contact.name || 'Candidate Name';
        if (emailEl) emailEl.textContent = contact.email || 'Email: Not detected';
        if (phoneEl) phoneEl.textContent = contact.phone || 'Phone: Not detected';

        if (githubEl) {
            if (contact.github) {
                githubEl.href = contact.github;
                githubEl.classList.remove('hidden');
            } else {
                githubEl.classList.add('hidden');
            }
        }

        if (linkedinEl) {
            if (contact.linkedin) {
                linkedinEl.href = contact.linkedin;
                linkedinEl.classList.remove('hidden');
            } else {
                linkedinEl.classList.add('hidden');
            }
        }

        if (statsEl && summary) {
            statsEl.textContent = `${summary.word_count || 0} Words | ${summary.estimated_pages || 1} Page(s) | ${summary.total_bullets_identified || 0} Bullets`;
        }
    }

    renderSkillsMatrix(skills) {
        const matchedContainer = document.getElementById('matched-skills-chips');
        const missingReqContainer = document.getElementById('missing-required-chips');
        const missingPrefContainer = document.getElementById('missing-preferred-chips');

        if (matchedContainer) {
            matchedContainer.innerHTML = (skills.matched_skills.length > 0)
                ? skills.matched_skills.map(s => `
                    <span class="inline-flex items-center px-2.5 py-1 rounded-md text-xs font-medium bg-emerald-950/80 text-emerald-300 border border-emerald-700/50">
                        <svg class="w-3 h-3 mr-1 text-emerald-400" fill="currentColor" viewBox="0 0 20 20"><path fill-rule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clip-rule="evenodd"></path></svg>
                        ${s}
                    </span>
                `).join('')
                : `<span class="text-xs text-slate-500 italic">No direct keyword matches found.</span>`;
        }

        if (missingReqContainer) {
            missingReqContainer.innerHTML = (skills.missing_required.length > 0)
                ? skills.missing_required.map(s => `
                    <span class="inline-flex items-center px-2.5 py-1 rounded-md text-xs font-medium bg-rose-950/80 text-rose-300 border border-rose-700/50">
                        <svg class="w-3 h-3 mr-1 text-rose-400" fill="currentColor" viewBox="0 0 20 20"><path fill-rule="evenodd" d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z" clip-rule="evenodd"></path></svg>
                        ${s}
                    </span>
                `).join('')
                : `<span class="text-xs text-emerald-400 font-medium">None! All mandatory skills covered.</span>`;
        }

        if (missingPrefContainer) {
            missingPrefContainer.innerHTML = (skills.missing_preferred.length > 0)
                ? skills.missing_preferred.map(s => `
                    <span class="inline-flex items-center px-2.5 py-1 rounded-md text-xs font-medium bg-amber-950/70 text-amber-300 border border-amber-700/50">
                        ${s}
                    </span>
                `).join('')
                : `<span class="text-xs text-slate-500 italic">None</span>`;
        }
    }

    renderAnomalies(anomalies) {
        const container = document.getElementById('anomalies-list-container');
        const badgeCount = document.getElementById('anomaly-tab-badge');
        const critCountEl = document.getElementById('count-crit-anomalies');
        const modCountEl = document.getElementById('count-mod-anomalies');

        if (badgeCount) {
            badgeCount.textContent = anomalies.length;
            badgeCount.classList.toggle('hidden', anomalies.length === 0);
        }

        const critCount = anomalies.filter(a => a.severity === 'CRITICAL').length;
        const modCount = anomalies.filter(a => a.severity === 'MODERATE').length;

        if (critCountEl) critCountEl.textContent = critCount;
        if (modCountEl) modCountEl.textContent = modCount;

        if (!container) return;

        if (anomalies.length === 0) {
            container.innerHTML = `
                <div class="p-6 rounded-xl bg-emerald-950/30 border border-emerald-800/60 text-center">
                    <svg class="w-10 h-10 text-emerald-400 mx-auto mb-2" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z"></path></svg>
                    <h4 class="text-sm font-bold text-white">Clean Application Profile!</h4>
                    <p class="text-xs text-emerald-300 mt-1">No keyword stuffing, AI boilerplate, or formatting anomalies detected.</p>
                </div>
            `;
            return;
        }

        const severityColors = {
            'CRITICAL': 'border-rose-600/70 bg-rose-950/20 text-rose-300',
            'MODERATE': 'border-amber-600/70 bg-amber-950/20 text-amber-300',
            'LOW': 'border-blue-600/70 bg-blue-950/20 text-blue-300'
        };

        const badgePills = {
            'CRITICAL': 'bg-rose-900/80 text-rose-200 border-rose-700',
            'MODERATE': 'bg-amber-900/80 text-amber-200 border-amber-700',
            'LOW': 'bg-blue-900/80 text-blue-200 border-blue-700'
        };

        container.innerHTML = anomalies.map(a => `
            <div class="p-4 rounded-xl border ${severityColors[a.severity] || severityColors['LOW']} space-y-2">
                <div class="flex items-center justify-between">
                    <div class="flex items-center space-x-2">
                        <span class="px-2 py-0.5 rounded text-[10px] font-bold border uppercase tracking-wider ${badgePills[a.severity]}">
                            ${a.severity}
                        </span>
                        <span class="text-xs font-mono text-slate-400">[${a.category}]</span>
                    </div>
                </div>
                <h4 class="text-sm font-bold text-white">${a.title}</h4>
                <p class="text-xs text-slate-300 leading-relaxed">${a.description}</p>
                
                ${a.evidence ? `
                    <div class="p-2 rounded bg-black/40 border border-slate-800 text-[11px] font-mono text-rose-300/90 break-words">
                        <span class="text-slate-500 font-bold block mb-0.5">Offending Evidence:</span>
                        "${a.evidence}"
                    </div>
                ` : ''}

                <div class="pt-2 border-t border-slate-800/80 text-xs text-emerald-300 flex items-start">
                    <span class="font-bold mr-1 shrink-0">Remediation:</span>
                    <span class="text-slate-300">${a.remediation}</span>
                </div>
            </div>
        `).join('');
    }

    renderBulletOptimizations(optimizations) {
        const container = document.getElementById('bullet-optimizations-container');
        if (!container) return;

        if (optimizations.length === 0) {
            container.innerHTML = `<p class="text-xs text-slate-400">All bullet points meet high ATS impact standards!</p>`;
            return;
        }

        container.innerHTML = optimizations.map((opt, i) => `
            <div class="p-4 rounded-xl glass-panel border border-slate-700/60 space-y-3">
                <div class="flex items-center justify-between text-xs text-slate-400">
                    <span class="font-mono text-indigo-400 font-semibold">Transformation #${i + 1} (${opt.framework})</span>
                    <button onclick="navigator.clipboard.writeText('${encodeURIComponent(opt.optimized)}'.replace(/%20/g, ' ')).then(() => alert('Copied optimized bullet to clipboard!'))" class="px-2.5 py-1 rounded bg-slate-800 hover:bg-slate-700 text-[11px] text-slate-300 border border-slate-600 transition flex items-center space-x-1">
                        <svg class="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z"></path></svg>
                        <span>Copy</span>
                    </button>
                </div>

                <div class="grid grid-cols-1 md:grid-cols-2 gap-3">
                    <div class="p-3 rounded-lg bg-rose-950/20 border border-rose-900/40">
                        <span class="text-[10px] uppercase font-bold text-rose-400 block mb-1">Before (Passive / Weak Duty)</span>
                        <p class="text-xs text-slate-300 leading-relaxed">&bull; ${opt.original}</p>
                    </div>
                    <div class="p-3 rounded-lg bg-emerald-950/20 border border-emerald-900/40">
                        <span class="text-[10px] uppercase font-bold text-emerald-400 block mb-1">After (Google X-Y-Z Formula)</span>
                        <p class="text-xs text-emerald-200 font-medium leading-relaxed">&bull; ${opt.optimized}</p>
                    </div>
                </div>

                <p class="text-[11px] text-slate-400 italic">
                    <span class="font-semibold text-slate-300 not-italic">Strategy:</span> ${opt.rationale}
                </p>
            </div>
        `).join('');
    }

    renderInterviewQuestions(questions) {
        const container = document.getElementById('interview-questions-container');
        if (!container) return;

        container.innerHTML = questions.map((q, i) => `
            <div class="p-4 rounded-xl glass-panel border border-slate-700/60 space-y-2">
                <div class="flex items-center justify-between">
                    <span class="px-2.5 py-0.5 rounded text-[10px] font-bold bg-indigo-900/60 text-indigo-300 border border-indigo-700">
                        ${q.category}
                    </span>
                    <span class="text-xs text-slate-500 font-mono">Question #${i + 1}</span>
                </div>
                <h4 class="text-sm font-semibold text-white leading-snug">"${q.question}"</h4>
                <p class="text-xs text-slate-400 leading-relaxed"><span class="font-bold text-slate-300">Why Interviewers Ask This:</span> ${q.rationale}</p>
                <div class="p-2.5 rounded-lg bg-slate-900/80 border border-slate-800 text-xs text-cyan-300 leading-relaxed">
                    <span class="font-bold text-cyan-400 block mb-0.5">Recommended Response Strategy:</span>
                    ${q.suggested_response_strategy}
                </div>
            </div>
        `).join('');
    }
}

// Global initialization
window.talentPulseApp = new TalentPulseApp();
