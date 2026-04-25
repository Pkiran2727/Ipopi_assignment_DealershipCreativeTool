import { useState, useEffect } from "react";
import axios from "axios";

const API_URL = "http://localhost:8080/api";

function App() {
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");

  const [accounts, setAccounts] = useState([]);
  const [dealerships, setDealerships] = useState([]);
  
  const [selectedAccountId, setSelectedAccountId] = useState("");
  const [selectedDealerIds, setSelectedDealerIds] = useState([]);
  const [file, setFile] = useState(null);
  
  const [formats, setFormats] = useState({
    square: true, // 1080x1080
    portrait: false, // 1080x1350
    story: false // 1080x1920
  });

  const [includeLogo, setIncludeLogo] = useState(true);
  const [logoOption, setLogoOption] = useState("default"); // 'default' or 'custom'
  const [customLogoFile, setCustomLogoFile] = useState(null);

  const [loading, setLoading] = useState(false);
  const [errorMessage, setErrorMessage] = useState("");
  const [successMessage, setSuccessMessage] = useState("");

  useEffect(() => {
    if (isLoggedIn) {
      axios.get(`${API_URL}/accounts`).then((res) => {
        setAccounts(res.data.accounts);
      }).catch(e => setErrorMessage("Error fetching accounts."));
    }
  }, [isLoggedIn]);

  useEffect(() => {
    if (selectedAccountId) {
      axios.get(`${API_URL}/dealerships/${selectedAccountId}`).then((res) => {
        setDealerships(res.data.dealerships);
        setSelectedDealerIds([]); // reset selection
      }).catch(e => setErrorMessage("Error fetching dealerships."));
    } else {
      setDealerships([]);
    }
  }, [selectedAccountId]);

  const [loginLoading, setLoginLoading] = useState(false);

  const handleLogin = async (e) => {
    e.preventDefault();
    setErrorMessage("");
    setLoginLoading(true);
    try {
      await axios.post(`${API_URL}/login`, { username, password });
      setIsLoggedIn(true);
    } catch (err) {
      if (err.response && err.response.data) {
        setErrorMessage(err.response.data.message || "Invalid credentials.");
      } else {
        setErrorMessage("Cannot connect to backend server.");
      }
    } finally {
      setLoginLoading(false);
    }
  };

  const handleDealerToggle = (id) => {
    if (selectedDealerIds.includes(id)) {
      setSelectedDealerIds(selectedDealerIds.filter(d => d !== id));
    } else {
      setSelectedDealerIds([...selectedDealerIds, id]);
    }
  };

  const handleGenerate = async () => {
    setErrorMessage("");
    setSuccessMessage("");
    
    if (!file || selectedDealerIds.length === 0) {
      setErrorMessage("Please upload a file and select at least one dealership.");
      return;
    }
    
    let fmts = [];
    if (formats.square) fmts.push("1080x1080");
    if (formats.portrait) fmts.push("1080x1350");
    if (formats.story) fmts.push("1080x1920");

    if (fmts.length === 0) {
      setErrorMessage("Please select at least one format.");
      return;
    }

    if (includeLogo && logoOption === "custom" && !customLogoFile) {
      setErrorMessage("Please upload a custom logo if the custom option is selected.");
      return;
    }

    setLoading(true);

    const formData = new FormData();
    formData.append("background", file);
    formData.append("dealership_ids", selectedDealerIds.join(","));
    formData.append("formats", fmts.join(","));
    formData.append("include_logo", includeLogo);
    
    if (includeLogo && logoOption === "custom" && customLogoFile) {
        formData.append("custom_logo", customLogoFile);
    }

    try {
      const response = await axios.post(`${API_URL}/generate`, formData, {
        responseType: "blob" 
      });
      
      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement("a");
      link.href = url;
      link.setAttribute("download", "creatives.zip");
      document.body.appendChild(link);
      link.click();
      
      setSuccessMessage("Creatives generated successfully!");
    } catch (err) {
      console.error(err);
      
      if (err.response && err.response.data && err.response.data.type !== 'application/zip') {
          // Attempt to read blob as text to show proper error
          const reader = new FileReader();
          reader.onload = () => {
              try {
                const errData = JSON.parse(reader.result);
                setErrorMessage(errData.error || "Error generating creatives.");
              } catch(e) {
                setErrorMessage("Backend error during creative generation.");
              }
          };
          reader.readAsText(err.response.data);
      } else {
          setErrorMessage("Error generating creatives. Please check the backend connection.");
      }
    } finally {
      setLoading(false);
    }
  };

  if (!isLoggedIn) {
      return (
          <div className="min-h-screen flex items-center justify-center bg-gray-50">
              <div className="bg-white p-8 rounded shadow-md w-96">
                <h2 className="text-2xl font-bold mb-6 text-center text-blue-600">Admin Login</h2>
                {errorMessage && <p className="text-red-500 mb-4 text-sm text-center">{errorMessage}</p>}
                <form onSubmit={handleLogin} className="space-y-4">
                    <div>
                        <label className="block text-sm font-medium mb-1">Username</label>
                        <input type="text" value={username} onChange={e => setUsername(e.target.value)} className="w-full border p-2 rounded" />
                    </div>
                    <div>
                        <label className="block text-sm font-medium mb-1">Password</label>
                        <input type="password" value={password} onChange={e => setPassword(e.target.value)} className="w-full border p-2 rounded" />
                    </div>
                    <button type="submit" disabled={loginLoading} className="w-full bg-blue-600 text-white font-bold py-2 rounded hover:bg-blue-700 disabled:opacity-50">{loginLoading ? "Logging in..." : "Login"}</button>
                </form>
              </div>
          </div>
      );
  }

  return (
    <div className="min-h-screen p-8 flex flex-col items-center bg-gray-50">
      <h1 className="text-3xl font-bold mb-8 text-blue-600">Dealership Creative Engine</h1>
      
      <div className="bg-white p-6 rounded shadow-md w-full max-w-2xl space-y-6">
        
        {errorMessage && <div className="bg-red-100 text-red-700 p-3 rounded">{errorMessage}</div>}
        {successMessage && <div className="bg-green-100 text-green-700 p-3 rounded">{successMessage}</div>}

        {/* Account Selection */}
        <div>
          <label className="block font-medium mb-1 text-gray-700">Select Brand / Account</label>
          <select 
            className="w-full border rounded p-2" 
            value={selectedAccountId} 
            onChange={(e) => setSelectedAccountId(e.target.value)}
          >
            <option value="">-- Choose Brand --</option>
            {accounts.map(acc => (
              <option key={acc.id} value={acc.id}>{acc.brand_name}</option>
            ))}
          </select>
        </div>

        {/* Dealership Selection */}
        {dealerships.length > 0 && (
          <div>
            <label className="block font-medium mb-2 text-gray-700">Select Dealerships (Bulk Option)</label>
            <div className="grid grid-cols-2 gap-2 max-h-48 overflow-y-auto border p-3 rounded bg-gray-50">
              {dealerships.map(dealer => (
                <label key={dealer.id} className="flex items-center space-x-2 cursor-pointer">
                  <input 
                    type="checkbox" 
                    checked={selectedDealerIds.includes(dealer.id)}
                    onChange={() => handleDealerToggle(dealer.id)}
                  />
                  <span className="text-sm">{dealer.dealership_name}</span>
                </label>
              ))}
            </div>
            <button 
              className="text-sm font-semibold text-blue-500 mt-2 hover:underline" 
              onClick={() => setSelectedDealerIds(dealerships.map(d => d.id))}
            >
              Select All
            </button>
          </div>
        )}

        {/* Formats */}
        <div>
           <label className="block font-medium mb-2 text-gray-700">Output Formats</label>
           <div className="flex space-x-4 text-sm">
             <label className="flex items-center space-x-1 cursor-pointer">
               <input type="checkbox" checked={formats.square} onChange={(e) => setFormats({...formats, square: e.target.checked})} />
               <span>Instagram Post (1080x1080)</span>
             </label>
             <label className="flex items-center space-x-1 cursor-pointer">
               <input type="checkbox" checked={formats.portrait} onChange={(e) => setFormats({...formats, portrait: e.target.checked})} />
               <span>Portrait (1080x1350)</span>
             </label>
             <label className="flex items-center space-x-1 cursor-pointer">
               <input type="checkbox" checked={formats.story} onChange={(e) => setFormats({...formats, story: e.target.checked})} />
               <span>Story (1080x1920)</span>
             </label>
           </div>
        </div>

        {/* Background Image Upload */}
        <div>
          <label className="block font-medium mb-1 text-gray-700">Upload Background Image (JPG/PNG)</label>
          <input 
            type="file" 
            accept="image/png, image/jpeg" 
            onChange={(e) => setFile(e.target.files[0])}
            className="border p-2 w-full rounded text-sm"
          />
        </div>

        {/* Asset Selection (Logo) */}
        <div className="border border-gray-200 p-4 rounded bg-gray-50">
          <label className="flex items-center space-x-2 font-medium mb-3 text-gray-700 cursor-pointer">
             <input type="checkbox" checked={includeLogo} onChange={(e) => setIncludeLogo(e.target.checked)} className="w-4 h-4 text-blue-600" />
             <span>Enable Logo placement on creative</span>
          </label>

          {includeLogo && (
             <div className="pl-6 space-y-3">
                <div className="flex space-x-4">
                  <label className="flex items-center space-x-1 text-sm cursor-pointer">
                     <input type="radio" name="logoOption" value="default" checked={logoOption === "default"} onChange={(e) => setLogoOption(e.target.value)} />
                     <span>Use predefined Logo (Auto-selected based on brightness)</span>
                  </label>
                  <label className="flex items-center space-x-1 text-sm cursor-pointer">
                     <input type="radio" name="logoOption" value="custom" checked={logoOption === "custom"} onChange={(e) => setLogoOption(e.target.value)} />
                     <span>Upload Custom Logo</span>
                  </label>
                </div>
                {logoOption === "custom" && (
                    <input 
                      type="file" 
                      accept="image/png, image/jpeg" 
                      onChange={(e) => setCustomLogoFile(e.target.files[0])}
                      className="border p-2 w-full rounded text-sm bg-white"
                    />
                )}
             </div>
          )}
        </div>

        <button 
          onClick={handleGenerate}
          disabled={loading || !file || selectedDealerIds.length === 0}
          className="w-full bg-blue-600 text-white font-bold py-3 rounded disabled:opacity-50 hover:bg-blue-700 transition flex items-center justify-center space-x-2"
        >
          {loading ? (
             <span>Running Generative AI Engine...</span>
          ) : (
             <span>Generate Bulk Creatives</span>
          )}
        </button>

      </div>
    </div>
  );
}

export default App;
