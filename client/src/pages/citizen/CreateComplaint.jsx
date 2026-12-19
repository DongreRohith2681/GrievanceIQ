import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import toast from "react-hot-toast";
import {
  ArrowLeft,
  FilePlus2,
  FileText,
  LoaderCircle,
  MapPin,
  Paperclip,
  Send,
  UploadCloud,
  X,
  Sparkles,
  Check,
  AlertCircle,
  Copy,
  Info
} from "lucide-react";
import API from "../../services/api";
import { checkDuplicateComplaints } from "../../services/complaints";

const categories = [
  "Road Maintenance",
  "Water Supply",
  "Sanitation",
  "Electricity",
  "Drainage",
  "Public Safety",
  "Other"
];

function CreateComplaint() {
  const navigate = useNavigate();
  const [form, setForm] = useState({ title: "", category: "", location: "", description: "" });
  const [errors, setErrors] = useState({});
  const [attachments, setAttachments] = useState([]);
  const [attachmentError, setAttachmentError] = useState("");
  const [_coordinates, setCoordinates] = useState(null);
  const [isLocating, setIsLocating] = useState(false);
  const [locationMessage, setLocationMessage] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);

  // ML Prediction States
  const [isPredicting, setIsPredicting] = useState(false);
  const [predictionResult, setPredictionResult] = useState(null);
  const [predictionError, setPredictionError] = useState("");
  const [lastPredictedDescription, setLastPredictedDescription] = useState("");

  // Day 15 Duplicate Detection States
  const [duplicates, setDuplicates] = useState([]);
  const [isCheckingDuplicates, setIsCheckingDuplicates] = useState(false);
  const [dismissedDuplicates, setDismissedDuplicates] = useState(false);

  const handleChange = (event) => {
    const { name, value } = event.target;
    setForm((current) => ({ ...current, [name]: value }));
    if (name === "location") setCoordinates(null);
    if (errors[name]) setErrors((current) => ({ ...current, [name]: "" }));
    if (name === "location") setLocationMessage("");
  };

  const handlePredictCategory = async () => {
    const desc = form.description.trim();
    if (!desc) {
      toast.error("Please enter a complaint description first.");
      return;
    }
    setIsPredicting(true);
    setPredictionError("");
    try {
      const response = await API.post("/ml/predict/nyc", { description: desc });
      const predictedCat = response.data.predicted_category;
      setPredictionResult(response.data);
      setLastPredictedDescription(desc);
      
      // Automatically set the category in the form
      setForm((current) => ({ ...current, category: predictedCat }));
      toast.success(`AI automatically selected category: ${predictedCat}`);
    } catch (error) {
      const detail = error.response?.data?.detail;
      const msg = typeof detail === "string" ? detail : error.message || "Unable to reach prediction service.";
      setPredictionError(msg);
      toast.error(msg);
    } finally {
      setIsPredicting(false);
    }
  };

  const handleCheckDuplicates = async () => {
    const desc = form.description.trim();
    if (!desc || desc.length < 5) {
      toast.error("Enter a detailed complaint description first to check for duplicates.");
      return;
    }
    setIsCheckingDuplicates(true);
    setDismissedDuplicates(false);
    try {
      const results = await checkDuplicateComplaints({
        description: desc,
        title: form.title || null,
        category: form.category || null,
        location: form.location || null
      });
      setDuplicates(results || []);
      if (!results || results.length === 0) {
        toast.success("No similar complaints found. You're ready to submit!");
      } else {
        toast(`Found ${results.length} similar existing reports`, { icon: "ℹ️" });
      }
    } catch (err) {
      toast.error("Unable to verify existing duplicates at this moment.");
    } finally {
      setIsCheckingDuplicates(false);
    }
  };

  const handleAcceptPrediction = (cat) => {
    setForm((current) => ({ ...current, category: cat }));
    toast.success(`Accepted category: ${cat}`);
  };

  const addAttachments = (fileList) => {
    const files = Array.from(fileList || []);
    const allowedTypes = ["image/jpeg", "image/png", "image/webp", "application/pdf"];
    const maxSize = 10 * 1024 * 1024;

    if (attachments.length + files.length > 5) {
      setAttachmentError("You can attach up to 5 files.");
      return;
    }

    const invalidFile = files.find((file) => !allowedTypes.includes(file.type) || file.size > maxSize);
    if (invalidFile) {
      setAttachmentError("Use JPG, PNG, WebP, or PDF files up to 10 MB each.");
      return;
    }

    setAttachments((current) => [
      ...current,
      ...files.map((file) => ({
        id: `${file.name}-${file.lastModified}-${Math.random()}`,
        file,
        preview: file.type.startsWith("image/") ? URL.createObjectURL(file) : null,
      })),
    ]);
    setAttachmentError("");
  };

  const removeAttachment = (attachmentId) => {
    setAttachments((current) => {
      const attachment = current.find((item) => item.id === attachmentId);
      if (attachment?.preview) URL.revokeObjectURL(attachment.preview);
      return current.filter((item) => item.id !== attachmentId);
    });
  };

  const handleUseCurrentLocation = () => {
    if (!navigator.geolocation) {
      setLocationMessage("Your browser does not support location access. Enter the location manually.");
      return;
    }

    setIsLocating(true);
    setLocationMessage("Finding your area, city, and state…");
    navigator.geolocation.getCurrentPosition(
      async ({ coords }) => {
        const latitude = Number(coords.latitude.toFixed(6));
        const longitude = Number(coords.longitude.toFixed(6));
        const savedCoordinates = { latitude, longitude };

        try {
          const response = await fetch(`https://nominatim.openstreetmap.org/reverse?format=jsonv2&lat=${latitude}&lon=${longitude}&zoom=18&addressdetails=1`, {
            headers: { Accept: "application/json" },
          });
          if (!response.ok) throw new Error("Address lookup failed");

          const result = await response.json();
          const address = result.address || {};
          const area = address.neighbourhood || address.suburb || address.village || address.town || address.city_district;
          const city = address.city || address.town || address.municipality || address.county;
          const state = address.state || address.region;
          const readableLocation = [area, city, state].filter(Boolean).filter((value, index, values) => values.indexOf(value) === index).join(", ");

          if (!readableLocation) throw new Error("No readable address found");
          setForm((current) => ({ ...current, location: readableLocation }));
          setLocationMessage("Current location selected. You can edit the address if needed.");
        } catch {
          setForm((current) => ({ ...current, location: "Current location selected — add your area, city, and state" }));
          setLocationMessage("We could not convert GPS into an address. Please enter the area, city, and state manually.");
        }

        setCoordinates(savedCoordinates);
        setErrors((current) => ({ ...current, location: "" }));
        setIsLocating(false);
      },
      (error) => {
        const message = error.code === error.PERMISSION_DENIED
          ? "Location permission was denied. Allow access in your browser or enter the location manually."
          : error.code === error.TIMEOUT
            ? "Location lookup timed out. Try again or enter the location manually."
            : "Could not determine your location. Check device location services or enter it manually.";
        setLocationMessage(message);
        setIsLocating(false);
      },
      { enableHighAccuracy: true, timeout: 10000, maximumAge: 60000 }
    );
  };

  const validate = () => {
    const nextErrors = {};
    if (!form.title.trim() || form.title.trim().length < 3) nextErrors.title = "Provide a title of at least 3 characters.";
    if (!form.category) nextErrors.category = "Select a category.";
    if (!form.location.trim() || form.location.trim().length < 2) nextErrors.location = "Provide an address or landmark.";
    if (!form.description.trim() || form.description.trim().length < 10) nextErrors.description = "Provide a description with at least 10 characters.";
    return nextErrors;
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    const nextErrors = validate();
    if (Object.keys(nextErrors).length > 0) {
      setErrors(nextErrors);
      return;
    }

    setIsSubmitting(true);
    try {
      await API.post("/complaints/", {
        title: form.title.trim(),
        category: form.category,
        location: form.location.trim(),
        description: form.description.trim(),
        priority: "Normal"
      });
      toast.success("Complaint submitted successfully!");
      navigate("/citizen/dashboard");
    } catch (err) {
      toast.error(err.response?.data?.detail || "Unable to submit complaint.");
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="mx-auto max-w-2xl space-y-6">
      <div className="flex items-center justify-between">
        <Link to="/citizen/dashboard" className="inline-flex items-center gap-2 text-sm font-medium text-slate-500 transition hover:text-[#176B4D]">
          <ArrowLeft size={16} /> Back to dashboard
        </Link>
        <span className="text-xs font-semibold uppercase tracking-wider text-[#176B4D]">New Complaint</span>
      </div>

      <header>
        <h1 className="text-2xl font-bold text-[#102C46]">File a Civic Grievance</h1>
        <p className="mt-1 text-sm text-slate-500">Provide details so the municipal team can investigate and resolve it.</p>
      </header>

      <form onSubmit={handleSubmit} className="space-y-5 rounded-2xl border border-slate-200 bg-white p-6 shadow-xs">
        <div>
          <label htmlFor="complaint-title" className="mb-2 block text-sm font-semibold text-[#172B3A]">Title</label>
          <input
            id="complaint-title"
            name="title"
            value={form.title}
            onChange={handleChange}
            maxLength={100}
            placeholder="e.g. Water pipe leaking near Main Crossroad"
            className="h-11 w-full rounded-xl border border-slate-200 px-3.5 text-sm outline-none transition focus:border-[#176B4D] focus:ring-2 focus:ring-[#176B4D]/10"
            aria-invalid={Boolean(errors.title)}
          />
          {errors.title && <p className="mt-1 text-xs text-rose-600">{errors.title}</p>}
        </div>

        <div>
          <div className="mb-2 flex items-center justify-between">
            <label htmlFor="complaint-category" className="text-sm font-semibold text-[#172B3A]">Category</label>
            <button
              type="button"
              onClick={handlePredictCategory}
              disabled={isPredicting}
              className="inline-flex items-center gap-1.5 rounded-lg border border-[#176B4D]/30 bg-[#176B4D]/[0.06] px-2.5 py-1 text-xs font-semibold text-[#176B4D] transition hover:bg-[#176B4D]/[0.12]"
            >
              <Sparkles size={13} className={isPredicting ? "animate-spin" : ""} />
              {isPredicting ? "Analyzing text…" : "Predict category with AI"}
            </button>
          </div>

          {predictionResult && (
            <div className="mb-3 rounded-xl border border-[#176B4D]/20 bg-[#176B4D]/[0.03] p-3 text-xs">
              <div className="flex items-center justify-between">
                <span className="font-semibold text-[#176B4D]">AI Suggested: {predictionResult.predicted_category}</span>
                {predictionResult.confidence && (
                  <span className="font-bold text-slate-500">Confidence: {(predictionResult.confidence * 100).toFixed(1)}%</span>
                )}
              </div>
              <p className="mt-1 text-slate-600">
                Based on your complaint description. You may accept the suggestion or pick any category manually.
              </p>
              {lastPredictedDescription !== form.description.trim() && (
                <p className="mt-1.5 flex items-center gap-1 font-medium text-amber-700">
                  <AlertCircle size={13} /> Description changed since last prediction.
                </p>
              )}
              <div className="mt-2.5 flex items-center gap-2">
                <button
                  type="button"
                  onClick={() => handleAcceptPrediction(predictionResult.predicted_category)}
                  className="inline-flex items-center gap-1 rounded-lg bg-[#176B4D] px-3 py-1.5 text-xs font-semibold text-white shadow-2xs hover:bg-[#13543d]"
                >
                  <Check size={13} /> Accept suggestion
                </button>
                <span className="text-slate-400">or choose from dropdown below</span>
              </div>
            </div>
          )}

          {predictionError && (
            <p className="mb-2 text-xs text-rose-600 flex items-center gap-1">
              <AlertCircle size={13} /> {predictionError}
            </p>
          )}

          <select
            id="complaint-category"
            name="category"
            value={form.category}
            onChange={handleChange}
            className="h-11 w-full rounded-xl border border-slate-200 bg-white px-3.5 text-sm text-[#172B3A] outline-none transition focus:border-[#176B4D]"
          >
            <option value="">Select the closest category</option>
            {categories.map((c) => (
              <option key={c} value={c}>{c}</option>
            ))}
          </select>
          {errors.category && <p className="mt-1 text-xs text-rose-600">{errors.category}</p>}
        </div>

        <div>
          <div className="mb-2 flex flex-wrap items-center justify-between gap-2">
            <label htmlFor="complaint-location" className="text-sm font-semibold text-[#172B3A]">Location</label>
            <button
              type="button"
              onClick={handleUseCurrentLocation}
              disabled={isLocating}
              className="inline-flex min-h-9 items-center gap-2 rounded-lg border border-[#176B4D]/20 bg-[#176B4D]/[0.04] px-3 text-xs font-semibold text-[#176B4D] hover:bg-[#176B4D]/[0.08]"
            >
              {isLocating ? <LoaderCircle size={15} className="animate-spin" /> : <MapPin size={15} />}
              {isLocating ? "Finding location…" : "Use my current location"}
            </button>
          </div>
          <div className="relative">
            <MapPin size={17} className="absolute left-3.5 top-1/2 -translate-y-1/2 text-slate-400" />
            <input
              id="complaint-location"
              name="location"
              value={form.location}
              onChange={handleChange}
              maxLength={140}
              placeholder="Street, area, ward or nearby landmark"
              className="h-11 w-full rounded-xl border border-slate-200 pl-10 pr-3.5 text-sm outline-none transition focus:border-[#176B4D]"
            />
          </div>
          {errors.location && <p className="mt-1 text-xs text-rose-600">{errors.location}</p>}
          {locationMessage && <p className="mt-1.5 text-xs text-[#176B4D]">{locationMessage}</p>}
        </div>

        <div>
          <div className="mb-2 flex items-center justify-between gap-3">
            <label htmlFor="complaint-description" className="text-sm font-semibold text-[#172B3A]">Description</label>
            <div className="flex items-center gap-3">
              <button
                type="button"
                onClick={handleCheckDuplicates}
                disabled={isCheckingDuplicates}
                className="inline-flex items-center gap-1 text-xs font-semibold text-[#176B4D] hover:underline"
              >
                <Copy size={12} />
                {isCheckingDuplicates ? "Checking similar…" : "Check for similar reports"}
              </button>
              <span className="text-xs text-slate-400">{form.description.length}/1000</span>
            </div>
          </div>
          <textarea
            id="complaint-description"
            name="description"
            value={form.description}
            onChange={handleChange}
            maxLength={1000}
            rows={5}
            placeholder="Describe what happened, where the issue is, and how long it has been present."
            className="w-full resize-y rounded-xl border border-slate-200 px-3.5 py-3 text-sm leading-6 outline-none transition focus:border-[#176B4D]"
          />
          {errors.description && <p className="mt-1 text-xs text-rose-600">{errors.description}</p>}
        </div>

        {/* Day 15 Duplicate Suggestion Mechanism */}
        {duplicates.length > 0 && !dismissedDuplicates && (
          <div className="rounded-xl border border-amber-200 bg-amber-50/60 p-4 space-y-3 text-xs">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-1.5 font-bold text-amber-900">
                <Info size={15} /> Potentially Similar Complaints Already Reported
              </div>
              <button
                type="button"
                onClick={() => setDismissedDuplicates(true)}
                className="text-[11px] font-semibold text-slate-500 hover:text-slate-800"
              >
                Dismiss & continue
              </button>
            </div>
            <p className="text-amber-800 text-[11px] leading-relaxed">
              We identified similar existing issues reported to the municipal department. If this is already recorded, you can track it, or proceed to submit your report below.
            </p>
            <div className="space-y-2">
              {duplicates.map((dup) => (
                <div key={dup.complaint_id} className="rounded-lg border border-amber-200/80 bg-white p-2.5 space-y-1 shadow-2xs">
                  <div className="flex items-center justify-between">
                    <span className="font-bold text-[#176B4D]">{dup.complaint_id}</span>
                    <div className="flex items-center gap-2">
                      <span className="rounded bg-amber-100 text-amber-900 px-1.5 py-0.2 font-bold text-[10px]">
                        {(dup.similarity_score * 100).toFixed(0)}% Similarity
                      </span>
                      <span className="rounded bg-slate-100 text-slate-700 px-1.5 py-0.2 text-[10px] font-semibold">
                        {dup.status}
                      </span>
                    </div>
                  </div>
                  <p className="font-semibold text-slate-800">{dup.title}</p>
                  <p className="text-[11px] text-slate-500 line-clamp-2">{dup.description}</p>
                  <p className="text-[10px] text-slate-400 font-medium">Department: {dup.department_name}</p>
                </div>
              ))}
            </div>
          </div>
        )}

        <div>
          <div className="mb-2 flex items-center justify-between gap-3">
            <div>
              <p className="text-sm font-semibold text-[#172B3B]">Supporting files <span className="font-normal text-slate-400">(optional)</span></p>
              <p className="mt-1 text-xs text-slate-500">Add photos or documents that help explain the issue.</p>
            </div>
            <span className="text-xs text-slate-400">{attachments.length}/5</span>
          </div>
          <label htmlFor="complaint-attachments" className="flex cursor-pointer flex-col items-center justify-center rounded-xl border border-dashed border-slate-300 bg-slate-50/70 px-4 py-6 text-center transition hover:border-[#176B4D]/50">
            <UploadCloud size={24} className="text-[#176B4D]" />
            <span className="mt-2 text-sm font-semibold text-[#172B3A]">Choose files or drag them here</span>
            <span className="mt-1 text-xs text-slate-500">JPG, PNG, WebP, or PDF · up to 10 MB each</span>
            <input id="complaint-attachments" type="file" multiple accept="image/jpeg,image/png,image/webp,application/pdf" onChange={(event) => { addAttachments(event.target.files); event.target.value = ""; }} className="sr-only" />
          </label>
          {attachmentError && <p className="mt-1.5 text-xs text-rose-600">{attachmentError}</p>}
          {attachments.length > 0 && (
            <ul className="mt-3 grid gap-2 sm:grid-cols-2">
              {attachments.map((attachment) => (
                <li key={attachment.id} className="flex min-w-0 items-center gap-3 rounded-xl border border-slate-200 bg-white p-2.5">
                  <span className="grid size-10 shrink-0 place-items-center overflow-hidden rounded-lg bg-slate-100 text-slate-500">
                    {attachment.preview ? <img src={attachment.preview} alt="" className="size-full object-cover" /> : <FileText size={18} />}
                  </span>
                  <span className="min-w-0 flex-1">
                    <span className="block truncate text-xs font-semibold text-[#172B3A]">{attachment.file.name}</span>
                    <span className="mt-0.5 block text-[10px] text-slate-500">{(attachment.file.size / 1024 / 1024).toFixed(2)} MB</span>
                  </span>
                  <button type="button" onClick={() => removeAttachment(attachment.id)} className="rounded-lg p-1.5 text-slate-400 hover:text-rose-600">
                    <X size={15} />
                  </button>
                </li>
              ))}
            </ul>
          )}
        </div>

        <div className="flex flex-col-reverse gap-3 border-t border-slate-100 pt-5 sm:flex-row sm:justify-end">
          <Link to="/citizen/dashboard" className="inline-flex min-h-11 items-center justify-center rounded-xl border border-slate-200 px-5 text-sm font-semibold text-slate-600 hover:bg-slate-50">
            Cancel
          </Link>
          <button
            type="submit"
            disabled={isSubmitting}
            className="inline-flex min-h-11 items-center justify-center gap-2 rounded-xl bg-[#176B4D] px-5 text-sm font-semibold text-white shadow-xs transition hover:bg-[#13543d] disabled:opacity-60"
          >
            {isSubmitting ? <LoaderCircle size={16} className="animate-spin" /> : <Send size={16} />}
            {isSubmitting ? "Submitting…" : "Submit report"}
          </button>
        </div>
      </form>
      <p className="text-center text-xs text-slate-400">Your report is securely submitted to CivicFix for municipal review.</p>
    </div>
  );
}

export default CreateComplaint;
