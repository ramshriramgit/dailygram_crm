<template>
  <div class="min-h-screen bg-gray-50 flex items-center justify-center p-4 sm:p-8">
    <div class="max-w-2xl w-full bg-white rounded-2xl shadow-xl overflow-hidden relative">
      <!-- Loading Overlay -->
      <div v-if="loadingState" class="absolute inset-0 bg-white/80 z-50 flex flex-col items-center justify-center">
        <svg class="animate-spin h-10 w-10 text-[#cc2b2b]" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
          <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
          <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
        </svg>
        <p class="mt-3 text-gray-600 font-medium animate-pulse">{{ loadingMsg }}</p>
      </div>

      <!-- Header Layer (Compressed for Step 2+) -->
      <div :class="['bg-white border-b border-gray-100 transition-all duration-500', step > 1 ? 'p-4' : 'p-8']">
        <div :class="['flex items-center gap-4 transition-all duration-500', step > 1 ? 'justify-start' : 'flex-col justify-center text-center']">
          <template v-if="eventDetails && eventDetails.event_logo">
            <img :src="eventDetails.event_logo" alt="Event Logo" :class="['object-contain drop-shadow-sm transition-all duration-500', step > 1 ? 'w-10 h-10' : 'w-32 h-32 mx-auto mb-4']" />
          </template>
          <template v-else>
            <img :src="'/assets/crm/images/logo.svg'" alt="Logo" :class="['object-contain transition-all duration-500', step > 1 ? 'h-6' : 'h-14 mx-auto mb-4']" />
          </template>
          
          <div :class="[step > 1 ? 'text-left' : 'text-center']">
            <h1 :class="['font-extrabold text-gray-900 tracking-tight transition-all duration-500', step > 1 ? 'text-sm' : 'text-2xl']">
              {{ step > 1 ? 'Nomination Progress' : 'Your Nomination Journey' }}
            </h1>
            <p v-if="eventDetails" class="text-[#cc2b2b] font-bold text-[16px] uppercase tracking-widest">{{ eventDetails.event_name }}</p>
          </div>

        </div>
        
        <!-- Enhanced Progress Stepper -->
        <div v-if="step >= 1 && step <= 5 && !loadingState" class="mt-6 px-4">
          <div class="flex items-center gap-2 h-1.5 bg-gray-100 rounded-full overflow-hidden">
            <div v-for="n in 5" :key="n" :class="[
              'flex-1 h-full transition-all duration-1000 ease-out',
              step >= n ? 'bg-[#cc2b2b]' : 'bg-transparent'
            ]"></div>
          </div>
          <div class="flex justify-between mt-3 px-1">
             <span class="text-[10px] font-black text-gray-400 uppercase tracking-[0.2em]">Phase {{ step }}/5: {{ ['Basics', 'Identity', 'Metrics', 'Visuals', 'Statement'][step-1] }}</span>
             <span class="text-[10px] font-black text-[#cc2b2b] uppercase tracking-[0.2em]">{{ Math.round((step/5)*100) }}% Complete</span>
          </div>
        </div>
      </div>

      <div class="p-8">
        <!-- Error Block -->
        <div v-if="!eventDetails && !loadingState" class="text-center py-10">
          <svg class="mx-auto h-12 w-12 text-gray-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
          </svg>
          <h3 class="mt-2 text-sm font-medium text-gray-900">Campaign Offline</h3>
          <p class="mt-1 text-sm text-gray-500">Missing valid tracking parameters.</p>
        </div>

        <template v-else-if="eventDetails">
          
          <div v-show="step === 1" class="animate-fade-in space-y-6">
            <div class="text-center mb-8">
              <h2 class="text-2xl font-bold text-gray-800">Hi, What's your name?</h2>
              <p class="text-gray-500 text-sm mt-1">Let's start your nomination with some basic details.</p>
            </div>

            <form @submit.prevent="generateSoftLead" class="space-y-5">
              <div class="grid grid-cols-1 md:grid-cols-12 gap-5">
                <!-- Name Row: Title, First, Last -->
                <div class="md:col-span-2">
                  <label class="block text-sm font-medium text-gray-700 mb-1">Title</label>
                  <select v-model="form.salutation" required class="w-full p-2.5 bg-gray-50 border border-gray-200 rounded-lg focus:ring-2 focus:ring-[#cc2b2b] outline-none">
                    <option v-for="s in ['Mr', 'Ms', 'Mrs', 'Dr', 'Miss', 'Prof']" :key="s" :value="s">{{ s }}</option>
                  </select>
                </div>
                <div class="md:col-span-5">
                  <label class="block text-sm font-medium text-gray-700 mb-1">First Name</label>
                  <input v-model="form.first_name" type="text" required class="w-full p-2.5 bg-gray-50 border border-gray-200 rounded-lg focus:ring-2 focus:ring-[#cc2b2b] outline-none" placeholder="John" />
                </div>
                <div class="md:col-span-5">
                  <label class="block text-sm font-medium text-gray-700 mb-1">Last Name</label>
                  <input v-model="form.last_name" type="text" required class="w-full p-2.5 bg-gray-50 border border-gray-200 rounded-lg focus:ring-2 focus:ring-[#cc2b2b] outline-none" placeholder="Doe" />
                </div>

                <div class="md:col-span-12">
                  <label class="block text-sm font-medium text-gray-700 mb-1">Brand Name / Organization</label>
                  <input v-model="form.brand_name" type="text" required class="w-full p-2.5 bg-gray-50 border border-gray-200 rounded-lg focus:ring-2 focus:ring-[#cc2b2b] outline-none" placeholder="e.g. Apple Inc." />
                </div>

                <!-- Contact Details -->
                <div class="md:col-span-6">
                  <label class="block text-sm font-medium text-gray-700 mb-1">Official Email</label>
                  <input v-model="form.email" type="email" required class="w-full p-2.5 bg-gray-50 border border-gray-200 rounded-lg focus:ring-2 focus:ring-[#cc2b2b] outline-none" />
                </div>
                <div class="md:col-span-6">
                  <label class="block text-sm font-medium text-gray-700 mb-1">Mobile (WhatsApp)</label>
                  <input v-model="form.mobile_number" type="tel" required class="w-full p-2.5 bg-gray-50 border border-gray-200 rounded-lg focus:ring-2 focus:ring-[#cc2b2b] outline-none" />
                </div>

                <!-- Category -->
                <div class="md:col-span-12 font-bold py-2 border-b border-gray-100 flex items-center gap-2">
                   <span class="w-1 h-4 bg-[#cc2b2b] rounded-full"></span>
                   <span class="text-xs uppercase tracking-widest text-gray-400">Context</span>
                </div>

                <div class="md:col-span-12">
                  <label class="block text-sm font-medium text-gray-700 mb-1">Nomination Category</label>
                  <select v-model="form.award_category" required class="w-full p-2.5 bg-gray-50 border border-gray-200 rounded-lg focus:ring-2 focus:ring-[#cc2b2b] outline-none font-bold">
                    <option value="">Select Category</option>
                    <option v-for="cat in ['Real Estate & Construction', 'Healthcare & Pharma', 'Education & EdTech', 'Finance & Fintech', 'Retail & E-commerce', 'Manufacturing & Logistics', 'Hospitality & Tourism', 'Media & Entertainment', 'Professional Services', 'IT & Software', 'Agriculture & Food Tech', 'Fashion & Lifestyle', 'Social Impact & NGO']" :key="cat" :value="cat">{{ cat }}</option>
                  </select>
                </div>

                <!-- Location -->
                <div class="md:col-span-6">
                  <label class="block text-sm font-medium text-gray-700 mb-1">City / District</label>
                  <input v-model="form.district" type="text" required class="w-full p-2.5 bg-gray-50 border border-gray-200 rounded-lg focus:ring-2 focus:ring-[#cc2b2b] outline-none" />
                </div>
                <div class="md:col-span-6">
                  <label class="block text-sm font-medium text-gray-700 mb-1">State</label>
                  <input v-model="form.state" type="text" list="indian-states" required class="w-full p-2.5 bg-gray-50 border border-gray-200 rounded-lg focus:ring-2 focus:ring-[#cc2b2b] outline-none" placeholder="Search State..." />
                  <datalist id="indian-states">
                    <option v-for="state in indianStates" :key="state" :value="state" />
                  </datalist>
                </div>
              </div>

              <!-- Micro Disclaimer -->
              <div class="bg-red-50 text-red-800 text-xs p-3 rounded-lg flex gap-2">
                <svg class="h-4 w-4 shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" /></svg>
                <p>Shortlisted nominees professionally contribute towards the jury process & event curation.</p>
              </div>

              <div class="mt-6">
                <!-- Step 1 explicit button for entry -->
                <button type="submit" class="w-full py-4 bg-gray-900 text-white font-black rounded-xl hover:bg-black transition shadow-lg cursor-pointer text-lg">
                  👉 Check Eligibility
                </button>
              </div>
            </form>
          </div>

          <!-- Phase 2: Business Identity -->
          <div v-show="step === 2" class="animate-fade-in space-y-6 text-left">

            <div class="text-center mb-8">
              <h2 class="text-2xl font-bold text-gray-800">Few more details to check eligibility</h2>
              <p class="text-gray-500 text-sm mt-1">We need these details to verify your organization's legitimacy.</p>
            </div>

            <div class="grid grid-cols-1 md:grid-cols-2 gap-5">
              <div class="col-span-2">
                <label class="block text-sm font-medium text-gray-700 mb-1">What is legal name of your company / brand?</label>
                <input v-model="form.company_name" type="text" class="w-full p-2.5 bg-gray-50 border border-gray-200 rounded-lg focus:ring-2 focus:ring-[#cc2b2b] outline-none" />
              </div>
              <div class="col-span-2 md:col-span-1">
                <label class="block text-sm font-medium text-gray-700 mb-1">Official business website (Optional)</label>
                <input v-model="form.company_website" type="url" placeholder="https://" class="w-full p-2.5 bg-gray-50 border border-gray-200 rounded-lg focus:ring-2 focus:ring-[#cc2b2b] outline-none" />
              </div>
              <div class="col-span-2 md:col-span-1">
                <label class="block text-sm font-medium text-gray-700 mb-1">Do you have a GST Registration? (Optional)</label>
                <div class="flex items-center gap-4 mt-2">
                   <label class="flex items-center gap-2 cursor-pointer">
                     <input type="radio" :value="1" v-model="form.has_gst" class="h-4 w-4 text-red-600" />
                     <span class="text-sm font-medium text-gray-700">Yes</span>
                   </label>
                   <label class="flex items-center gap-2 cursor-pointer">
                     <input type="radio" :value="0" v-model="form.has_gst" class="h-4 w-4 text-red-600" />
                     <span class="text-sm font-medium text-gray-700">No</span>
                   </label>
                </div>
              </div>
              <div v-if="form.has_gst" class="col-span-2 md:col-span-1 animate-fade-in">
                <label class="block text-sm font-medium text-gray-700 mb-1">GST Number for verification?</label>
                <input v-model="form.gst_number" type="text" class="w-full p-2.5 bg-gray-50 border border-gray-200 rounded-lg focus:ring-2 focus:ring-[#cc2b2b] outline-none" />
              </div>
              <div class="col-span-2">
                <label class="block text-sm font-medium text-gray-700 mb-1">How is your business registered?</label>
                <select v-model="form.company_type" class="w-full p-2.5 bg-gray-50 border border-gray-200 rounded-lg focus:ring-2 focus:ring-[#cc2b2b] outline-none">
                  <option value="">Select Type</option>
                  <option v-for="opt in ['Private Limited', 'Limited', 'Proprietorship', 'Partnership', 'NGO']" :key="opt" :value="opt">{{ opt }}</option>
                </select>
              </div>
            </div>

            <p class="text-center text-[10px] text-gray-400 mt-3 italic">Verified businesses have a 1.8x higher jury engagement rate.</p>
          </div>

          <!-- Phase 3: Growth & Presence -->
          <div v-show="step === 3" class="animate-fade-in space-y-6 text-left">

            <div class="text-center mb-8">
              <h2 class="text-2xl font-bold text-gray-800">Growth & Social Presence</h2>
              <p class="text-gray-500 text-sm mt-1">The jury loves seeing active brands with a growing team.</p>
            </div>

            <div class="grid grid-cols-1 md:grid-cols-2 gap-5">
              <div>
                <label class="block text-sm font-medium text-gray-700 mb-1">How old is your business?</label>
                <select v-model="form.incrporation_date" class="w-full p-2.5 bg-gray-50 border border-gray-200 rounded-lg focus:ring-2 focus:ring-[#cc2b2b] outline-none">
                  <option value="0 to 5 years">0 to 5 years</option>
                  <option value="5 to 10 years">5 to 10 years</option>
                  <option value="10+ years">10+ years</option>
                </select>
              </div>
              <div>
                <label class="block text-sm font-medium text-gray-700 mb-1">Whats company annual turnover?</label>
                <select v-model="form.annual_revenue" class="w-full p-2.5 bg-gray-50 border border-gray-200 rounded-lg focus:ring-2 focus:ring-[#cc2b2b] outline-none">
                  <option value="0 to 1 crore">0 to 1 crore</option>
                  <option value="1 to 5 crore">1 to 5 crore</option>
                  <option value="5+ crores">5+ crores</option>
                </select>
              </div>
              <div>
                <label class="block text-sm font-medium text-gray-700 mb-1">What is your current team size? (Optional)</label>
                <select v-model="form.no_of_employees" class="w-full p-2.5 bg-gray-50 border border-gray-200 rounded-lg focus:ring-2 focus:ring-[#cc2b2b] outline-none">
                  <option v-for="opt in ['1-10', '11-50', '51-200', '201-500', '500+']" :key="opt" :value="opt">{{ opt }}</option>
                </select>
              </div>
              <div class="col-span-2">
                <label class="block text-sm font-medium text-gray-700 mb-1">Instagram URL (Brand) (Optional)</label>
                <input v-model="form.instagram_brand" type="url" placeholder="https://instagram.com/..." class="w-full p-2.5 bg-gray-50 border border-gray-200 rounded-lg focus:ring-2 focus:ring-[#cc2b2b] outline-none" />
                <p class="text-[10px] text-gray-400 mt-1 italic">We will tag / mention you on our social media profiles</p>
              </div>
            </div>

            <p class="text-center text-[10px] text-gray-400 mt-3 italic">Active brand presence increases jury trust scores by up to 22%.</p>
          </div>

          <!-- Phase 4: Creative Validation -->
          <div v-show="step === 4" class="animate-fade-in space-y-6 text-left">

            <div class="text-center mb-8">
              <h2 class="text-2xl font-bold text-gray-800">Visual Identity</h2>
              <p class="text-gray-500 text-sm mt-1">High-quality visuals significantly improve jury perception.</p>
            </div>

            <div class="space-y-6 max-w-md mx-auto">
              <!-- Brand Logo -->
              <div class="bg-gray-50 border border-gray-200 rounded-xl p-5">
                <h4 class="font-bold text-gray-800 mb-1">Brand Logo <span class="text-gray-400 font-normal">(Optional)</span></h4>
                <p class="text-[10px] text-gray-500 mb-3 uppercase tracking-wider">Used for the award announcement wall</p>
                <div v-if="!uploadsCompleted.nominee_brand_logo">
                  <input type="file" accept="image/*" @change="e => handleFileUpload(e, 'nominee_brand_logo')" class="block w-full text-xs text-gray-400 file:mr-3 file:py-2 file:px-4 file:rounded-full file:border-0 file:text-xs file:font-semibold file:bg-red-50 file:text-red-700 hover:file:bg-red-100 cursor-pointer" />
                </div>
                <div v-else class="text-green-600 font-bold bg-green-50 border border-green-100 p-2 rounded-lg text-xs flex items-center gap-2">
                  <svg class="h-4 w-4" fill="currentColor" viewBox="0 0 20 20"><path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd" /></svg>
                  Logo Received
                </div>
              </div>

              <!-- Nominee Photo -->
              <div class="bg-gray-50 border border-gray-200 rounded-xl p-5 relative overflow-hidden">
                <div v-if="loadingState && loadingMsg.includes('Headshot')" class="absolute inset-0 bg-white/60 backdrop-blur-[1px] z-10 flex items-center justify-center">
                  <div class="flex flex-col items-center gap-2">
                    <div class="h-6 w-6 border-2 border-[#cc2b2b] border-t-transparent rounded-full animate-spin"></div>
                    <span class="text-[9px] font-bold text-gray-500 uppercase tracking-widest">Uploading...</span>
                  </div>
                </div>
                <h4 class="font-bold text-gray-800 mb-1">Nominee Photo</h4>
                <p class="text-[10px] text-gray-500 mb-3 uppercase tracking-wider">High-res headshot for PR & Creatives</p>
                <div v-if="!uploadsCompleted.nominee_photo">
                  <input type="file" accept="image/*" @change="e => handleFileUpload(e, 'nominee_photo')" class="block w-full text-xs text-gray-400 file:mr-3 file:py-2 file:px-4 file:rounded-full file:border-0 file:text-xs file:font-semibold file:bg-red-50 file:text-red-700 hover:file:bg-red-100 cursor-pointer" />
                </div>
                <div v-else class="text-green-600 font-bold bg-green-50 border border-green-100 p-2 rounded-lg text-xs flex items-center gap-2">
                  <svg class="h-4 w-4" fill="currentColor" viewBox="0 0 20 20"><path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd" /></svg>
                  Photo Received
                </div>
              </div>
            </div>

            <p class="text-center text-[10px] text-gray-400 mt-3 italic">High-res visuals help us prepare your 'Winner' creative in advance.</p>
          </div>

          <!-- Phase 5: Final Submission -->
          <div v-show="step === 5" class="animate-fade-in flex flex-col items-center">
            
            <div class="h-20 w-20 rounded-full bg-amber-50 flex items-center justify-center mb-6 shadow-sm border border-amber-100">
               <svg class="h-10 w-10 text-amber-500" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z" /></svg>
            </div>

            <h2 class="text-2xl font-bold text-gray-900 mb-2">Final Review</h2>
            <p class="text-gray-500 mb-10 text-center">Please confirm your nomination statement before submitting to the jury.</p>
            <div class="bg-gray-50/50 border border-gray-100 p-8 sm:p-10 rounded-3xl w-full max-w-xl mb-10 relative">
              <div class="absolute top-2 left-6 text-[80px] text-gray-200 font-serif leading-none opacity-50 pointer-events-none">&#8220;</div>
              <p class="text-[20px] sm:text-[24px] font-medium text-gray-700 leading-relaxed relative z-10 text-center pt-2 pb-2">
                I am applying for recognition as a leader in 
                <span class="inline-block px-3 py-0.5 bg-amber-100 text-amber-800 border border-amber-200 rounded-md font-bold mx-1 shadow-sm mt-1 sm:mt-0">
                   {{ form.award_category || 'my industry' }}
                </span> 
                for my work &#38; contribution.
              </p>
              <div class="absolute -bottom-8 right-6 text-[80px] text-gray-200 font-serif leading-none opacity-50 pointer-events-none">&#8221;</div>
            </div>

            <!-- Certificate Name Choice -->
            <div class="w-full max-w-xl mb-10 bg-white border border-gray-100 rounded-3xl p-6 shadow-sm">
               <p class="text-xs font-bold text-gray-900 mb-4 flex items-center gap-2">
                 <svg class="w-4 h-4 text-amber-500" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z" /></svg>
                 Select Identity for Recognition Certificate
               </p>
               
               <div class="space-y-3 mb-6 px-1">
                  <!-- Personal Identity Choice -->
                  <div 
                    @click="form.certificate_name = (form.salutation ? form.salutation + ' ' : '') + (form.first_name || '') + ' ' + (form.last_name || '')"
                    :class="[
                      'relative p-5 rounded-2xl border-2 transition-all cursor-pointer flex items-center justify-between group active:scale-[0.98]',
                      form.certificate_name === ((form.salutation ? form.salutation + ' ' : '') + (form.first_name || '') + ' ' + (form.last_name || '')) 
                        ? 'border-amber-500 bg-amber-50 ring-4 ring-amber-500/10 shadow-md' 
                        : 'border-gray-50 bg-gray-50 hover:border-amber-200'
                    ]"
                  >
                    <div class="flex flex-col text-left">
                      <p class="text-[9px] font-black text-amber-600 uppercase tracking-[0.2em] mb-1 opacity-80">Personal Identity</p>
                      <p class="text-[13px] font-black text-gray-900">{{ form.salutation }} {{ form.first_name }} {{ form.last_name }}</p>
                    </div>
                    <div :class="['h-7 w-7 rounded-full border-2 flex items-center justify-center transition-all', form.certificate_name === ((form.salutation ? form.salutation + ' ' : '') + (form.first_name || '') + ' ' + (form.last_name || '')) ? 'border-amber-500 bg-amber-500 scale-110' : 'border-gray-200 bg-white']">
                       <svg v-if="form.certificate_name === ((form.salutation ? form.salutation + ' ' : '') + (form.first_name || '') + ' ' + (form.last_name || ''))" class="h-4 w-4 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="4"><path stroke-linecap="round" stroke-linejoin="round" d="M5 13l4 4L19 7" /></svg>
                    </div>
                  </div>

                  <!-- Organization Brand Choice -->
                  <div 
                    @click="form.certificate_name = form.brand_name"
                    :class="[
                      'relative p-5 rounded-2xl border-2 transition-all cursor-pointer flex items-center justify-between group active:scale-[0.98]',
                      form.certificate_name === form.brand_name 
                        ? 'border-amber-500 bg-amber-50 ring-4 ring-amber-500/10 shadow-md' 
                        : 'border-gray-50 bg-gray-50 hover:border-amber-200'
                    ]"
                  >
                    <div class="flex flex-col text-left">
                      <p class="text-[9px] font-black text-amber-600 uppercase tracking-[0.2em] mb-1 opacity-80">Organization Brand</p>
                      <p class="text-[13px] font-black text-gray-900">{{ form.brand_name }}</p>
                    </div>
                    <div :class="['h-7 w-7 rounded-full border-2 flex items-center justify-center transition-all', form.certificate_name === form.brand_name ? 'border-amber-500 bg-amber-500 scale-110' : 'border-gray-200 bg-white']">
                       <svg v-if="form.certificate_name === form.brand_name" class="h-4 w-4 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="4"><path stroke-linecap="round" stroke-linejoin="round" d="M5 13l4 4L19 7" /></svg>
                    </div>
                  </div>
               </div>
               
               <div v-if="form.certificate_name !== form.client_name && form.certificate_name !== form.company_name" class="px-2">
                  <input 
                    type="text" 
                    v-model="form.certificate_name" 
                    class="w-full bg-transparent border-0 border-b border-gray-200 focus:ring-0 focus:border-amber-400 text-sm font-black text-gray-900 p-0 pb-1"
                    placeholder="Custom Name"
                  />
               </div>
               <p class="text-[10px] text-gray-400 mt-2 px-1">Choose the official identity for your framed recognition.</p>
            </div>

            <label class="flex items-start gap-4 p-5 bg-white border border-gray-200 rounded-2xl cursor-pointer hover:bg-gray-50 transition w-full max-w-xl shadow-sm">
              <div class="pt-1">
                <input type="checkbox" v-model="form.terms_agreed" class="w-5 h-5 text-amber-500 bg-gray-100 border-gray-300 rounded focus:ring-amber-500 focus:ring-2 cursor-pointer shadow-inner">
              </div>
              <div class="text-[13px] text-gray-600 leading-relaxed">
                I confirm the above statement and the details provided accurately represent my professional profile. I understand the Jury&#8217;s decision is final and binding.
              </div>
            </label>

          </div>

          <!-- Phase 6: The Review Gate -->
          <div v-show="step === 6" class="animate-fade-in text-center py-10 max-w-lg mx-auto">
            <div class="flex flex-col items-center gap-6 mb-8">
              <div class="inline-flex items-center justify-center h-28 w-28 rounded-full bg-green-50 text-green-600 shadow-[0_0_50px_rgba(22,163,74,0.15)] animate-pulse border-4 border-white">
                <svg class="h-14 w-14" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" /></svg>
              </div>
              
              <div class="flex flex-col items-center gap-2">
                <div class="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-red-50 border border-red-100 shadow-sm">
                  <span class="relative flex h-2 w-2">
                    <span class="animate-ping absolute inline-flex h-full w-full rounded-full bg-red-400 opacity-75"></span>
                    <span class="relative inline-flex rounded-full h-2 w-2 bg-red-500"></span>
                  </span>
                  <span class="text-[10px] font-black text-red-600 uppercase tracking-widest">High Demand Category</span>
                </div>
                <p class="text-[10px] font-black text-gray-400 uppercase tracking-widest mt-1">Ref ID: #{{ lead_name || 'CRM-NOM-772' }}</p>
              </div>
            </div>

            <h2 class="text-3xl font-black text-gray-900 mb-2 tracking-tight">Nomination Submitted</h2>
            <p class="text-gray-600 mb-8 px-6 text-sm">Your profile has been successfully received for Jury Review. Due to an influx of high-tier applications, evaluation times are averaging <span class="font-bold text-gray-900 border-b-2 border-amber-400">18–36 hrs</span>.</p>

            <!-- Nominee Summary Card -->
            <div class="bg-gray-50/50 border border-gray-100 rounded-3xl p-6 mb-10 text-left backdrop-blur-sm">
               <p class="text-[10px] font-black text-gray-400 uppercase tracking-[0.2em] mb-4">Submission Summary</p>
               
               <div class="grid grid-cols-2 gap-x-6 gap-y-5">
                  <div>
                    <p class="text-[9px] font-bold text-gray-400 uppercase tracking-wider mb-1">Nominee</p>
                    <p class="text-xs font-black text-gray-900 truncate">{{ form.client_name }}</p>
                  </div>
                  <div>
                    <p class="text-[9px] font-bold text-gray-400 uppercase tracking-wider mb-1">Legal Company</p>
                    <p class="text-xs font-black text-gray-900 truncate">{{ form.company_name }}</p>
                  </div>
                  <div>
                    <p class="text-[9px] font-bold text-amber-600 uppercase tracking-wider mb-1">Name on Certificate</p>
                    <p class="text-xs font-black text-gray-900 truncate">{{ form.certificate_name }}</p>
                  </div>
                  <div>
                    <p class="text-[9px] font-bold text-gray-400 uppercase tracking-wider mb-1">Category</p>
                    <p class="text-xs font-black text-gray-900 truncate">{{ form.award_category }}</p>
                  </div>
               </div>
            </div>
            


            <!-- Ego-Bait: Social Media Placeholder -->
            <div class="mb-10 group cursor-pointer relative mt-12">
               <p class="text-[10px] font-black text-gray-400 uppercase tracking-[0.3em] mb-6 opacity-80">Shortlist Creative Preview (Draft)</p>
               <div class="relative max-w-[240px] mx-auto rounded-xl overflow-hidden shadow-2xl transition-transform group-hover:scale-105">
                 <div class="absolute inset-0 bg-black/40 backdrop-blur-md z-10 flex flex-col items-center justify-center text-white p-4">
                    <svg class="w-8 h-8 mb-2 opacity-50" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z"/></svg>
                    <p class="text-[10px] font-black uppercase tracking-widest text-center">Unlocks Upon<br>Shortlisting</p>
                 </div>
                 <div class="aspect-square bg-gradient-to-br from-gray-900 to-amber-900 p-6 flex flex-col justify-between text-left">
                    <div class="h-4 w-24 bg-white/20 rounded"></div>
                    <div>
                      <div class="h-2 w-full bg-white/10 rounded mb-2"></div>
                      <div class="h-6 w-3/4 bg-amber-400/50 rounded mb-4"></div>
                      <div class="h-2 w-1/2 bg-white/10 rounded"></div>
                    </div>
                 </div>
               </div>
            </div>

            <!-- Live Status Grid -->
            <div class="grid grid-cols-2 gap-4 mb-8">
              <div class="bg-white border border-gray-100 p-4 rounded-2xl shadow-sm">
                <p class="text-[10px] font-black text-gray-400 uppercase tracking-widest mb-1">Queue Position</p>
                <p class="text-2xl font-black text-gray-900">#{{ queuePosition }}</p>
                <p class="text-[10px] text-gray-500 mt-1">out of 142 nominees</p>
              </div>
              <div class="bg-white border border-gray-100 p-4 rounded-2xl shadow-sm">
                <p class="text-[10px] font-black text-gray-400 uppercase tracking-widest mb-1">Category Slots</p>
                <p class="text-2xl font-black text-red-600">{{ remainingSlots }} Left</p>
                <p class="text-[10px] text-gray-500 mt-1">for {{ form.award_category }}</p>
              </div>
            </div>


          </div>

          <!-- Phase 7: Shortlisted Checkout -->
          <div v-show="step === 7" class="animate-fade-in space-y-8 text-left">
            <div class="text-center mb-10">
              <div class="inline-flex items-center gap-2 px-3 py-1 bg-green-50 text-green-700 rounded-full text-[10px] font-black uppercase tracking-widest mb-4">
                <span class="h-2 w-2 bg-green-500 rounded-full animate-ping"></span>
                Official Shortlist Confirmed
              </div>
              <h2 class="text-3xl font-black text-gray-900 tracking-tight">Congratulations, {{ form.client_name.split(' ')[0] }}!</h2>
              <p class="text-gray-500 text-sm mt-2">The Jury has recognized your profile as a Top Contender for the Awards.</p>
            </div>

            <!-- Pre-Payment: Legal Identity for Invoicing -->
            <div class="bg-gray-900 rounded-3xl p-6 text-white shadow-2xl relative overflow-hidden">
               <div class="absolute -top-10 -right-10 h-32 w-32 bg-white/5 rounded-full blur-2xl"></div>
               <div class="relative z-10">
                 <div class="flex items-center gap-3 mb-4">
                    <span class="text-xl">🧾</span>
                    <h3 class="text-sm font-black uppercase tracking-widest text-amber-400">Invoice Information</h3>
                 </div>
                 <div class="space-y-4">
                    <div>
                      <label class="block text-[10px] font-bold text-gray-400 uppercase tracking-wider mb-1.5 ml-1">Company Legal Name / GST Entity</label>
                      <input 
                        v-model="form.legal_name" 
                        type="text" 
                        required 
                        class="w-full bg-white/10 border border-white/20 rounded-xl px-4 py-3 text-sm focus:ring-2 focus:ring-amber-400 outline-none placeholder-white/30" 
                        placeholder="e.g. Acme Tech Solutions Pvt Ltd"
                      />
                    </div>
                 </div>
               </div>
            </div>

            <!-- The Pivot: Two Bento Cards -->
            <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
               <!-- Option A: Basic Digital -->
               <div 
                 @click="selectedOption = 'digital'"
                 :class="[
                    'relative overflow-hidden group cursor-pointer border-2 transition-all p-6 rounded-3xl',
                    selectedOption === 'digital' ? 'border-gray-900 bg-gray-50 shadow-lg' : 'border-gray-100 bg-white hover:border-gray-200'
                 ]"
               >
                  <div class="mb-4 h-12 w-12 rounded-xl bg-gray-100 flex items-center justify-center text-2xl">📜</div>
                  <h3 class="text-lg font-black text-gray-900 leading-tight mb-2">Basic Digital Recognition</h3>
                  <p class="text-xs text-gray-500 mb-6 leading-relaxed">Secure your nomination and download your digital certificate. Does not include gala entry.</p>
                  
                  <div class="flex items-baseline gap-1 mt-auto">
                    <span class="text-2xl font-black text-gray-900">₹0</span>
                    <span class="text-[10px] text-gray-400 font-bold">Standard</span>
                  </div>

                  <div v-if="selectedOption === 'digital'" class="absolute top-4 right-4 text-gray-900">
                    <svg class="h-6 w-6" fill="currentColor" viewBox="0 0 20 20"><path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd" /></svg>
                  </div>
               </div>

               <!-- Option B: Premium Gala -->
               <div 
                 @click="selectedOption = 'gala'"
                 :class="[
                    'relative overflow-hidden group cursor-pointer border-2 transition-all p-6 rounded-3xl group',
                    selectedOption === 'gala' ? 'border-[#cc2b2b] bg-red-50/30 shadow-lg' : 'border-gray-100 bg-white hover:border-red-100'
                 ]"
               >
                  <!-- Recommended Badge -->
                  <div class="absolute top-0 right-0 bg-[#cc2b2b] text-white px-3 py-1 text-[8px] font-black uppercase tracking-widest rounded-bl-xl">Recommended</div>
                  
                  <div class="mb-4 h-12 w-12 rounded-xl bg-[#cc2b2b]/10 flex items-center justify-center text-2xl">🏆</div>
                  <h3 class="text-lg font-black text-gray-900 leading-tight mb-2 text-[#cc2b2b]">Attendance & Ceremony</h3>
                  <p class="text-xs text-gray-600 mb-6 leading-relaxed font-medium">Full VIP Experience: Trophy, Celebrity Meet, Red Carpet Brunch & Media Spotlight.</p>
                  
                  <div class="flex items-baseline gap-1 mt-auto">
                    <span class="text-2xl font-black text-gray-900">₹{{ eventDetails.nomination_fees }}</span>
                    <span class="text-[10px] text-gray-400 font-bold uppercase">All Inclusive</span>
                  </div>

                  <div v-if="selectedOption === 'gala'" class="absolute top-4 right-0 mt-6 mr-10 text-[#cc2b2b]">
                    <svg class="h-6 w-6" fill="currentColor" viewBox="0 0 20 20"><path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd" /></svg>
                  </div>
               </div>
            </div>

            <!-- Transparency / Objection Handler Box -->
            <div class="bg-gray-50 border border-gray-100 p-6 rounded-3xl">
               <h4 class="text-xs font-black uppercase tracking-widest text-gray-400 mb-4">Where your contribution goes</h4>
               <div class="grid grid-cols-2 sm:grid-cols-3 gap-4 text-[11px] font-bold text-gray-600">
                  <div class="flex items-center gap-2">👨‍⚖️ Jury Ops</div>
                  <div class="flex items-center gap-2">🎥 Media Assets</div>
                  <div class="flex items-center gap-2">🍤 VIP Brunch</div>
                  <div class="flex items-center gap-2">🏆 Lead Trophy</div>
                  <div class="flex items-center gap-2">🎨 Event PR</div>
                  <div class="flex items-center gap-2">🤝 Networking</div>
               </div>
            </div>

            <div v-if="selectedOption === 'gala'" class="bg-amber-50 border border-amber-100 p-5 rounded-2xl flex flex-col sm:flex-row sm:items-center justify-between gap-4">
              <div class="flex flex-col">
                <span class="text-[11px] text-amber-700 font-black uppercase tracking-wide">Bring your team along?</span>
                <span class="text-[10px] text-amber-600 italic">2 VIP Entry Passes (+ Lunch) included</span>
              </div>
              <div class="flex items-center space-x-3 w-full sm:w-auto justify-between sm:mt-0">
                <div class="flex items-center border border-amber-200 bg-white rounded-lg overflow-hidden">
                  <button type="button" @click="extraPasses > 0 ? extraPasses-- : null" class="px-3 py-1 hover:bg-amber-50 font-bold">-</button>
                  <input type="text" readonly :value="extraPasses" class="w-8 text-center text-xs font-black outline-none py-1" />
                  <button type="button" @click="extraPasses++" class="px-3 py-1 hover:bg-amber-50 font-bold">+</button>
                </div>
                <span class="font-black text-gray-900 text-base">₹{{ eventDetails.nomination_fees + (extraPasses * eventDetails.entry_pass_fees) }}</span>
              </div>
            </div>

            <div class="p-5 bg-white border border-gray-100 shadow-sm rounded-2xl mb-8">
              <label class="flex items-start gap-4 cursor-pointer">
                <div class="pt-0.5">
                  <input type="checkbox" v-model="shortlistAck" class="h-5 w-5 text-gray-900 rounded border-gray-300 focus:ring-gray-900" />
                </div>
                <span class="text-[12px] text-gray-600 leading-relaxed font-medium">
                  I understand that this contribution supports the independent jury process, high-quality event curation, and official recognition logistics.
                </span>
              </label>
            </div>

            <!-- Primary Action Button -->
            <button 
              @click="handleGlobalNext" 
              :disabled="!shortlistAck"
              :class="[
                'w-full py-5 font-black rounded-2xl transition shadow-xl flex flex-col items-center justify-center gap-1 group',
                shortlistAck 
                  ? (selectedOption === 'gala' ? 'bg-[#cc2b2b] text-white hover:bg-black' : 'bg-gray-900 text-white hover:bg-black') 
                  : 'bg-gray-100 text-gray-400 cursor-not-allowed shadow-none'
              ]"
            >
              <span class="text-lg uppercase tracking-widest">
                {{ selectedOption === 'gala' ? 'Confirm Gala Entry' : 'Unlock Digital Recognition' }}
              </span>
              <span class="text-[9px] font-bold opacity-70">
                {{ selectedOption === 'gala' ? 'Proceed to Secure Payment Gateway' : 'Free Download for Shortlisted Nominees' }}
              </span>
            </button>
            <p class="text-center text-[10px] text-gray-400 italic">Official recognition is guaranteed for all shortlisted candidates. Ceremony requires pass confirmation.</p>
          </div>

          <!-- Phase 8: Confirmed -->
          <div v-show="step === 8" class="animate-fade-in text-center py-8">
            <div class="bg-white rounded-[40px] p-8 sm:p-12 border border-gray-100 shadow-2xl max-w-md mx-auto relative overflow-hidden">
              <!-- Success Glow -->
              <div class="absolute -top-12 -left-12 h-40 w-40 bg-green-100/30 rounded-full blur-3xl"></div>
              
              <div class="h-24 w-24 bg-green-50 text-green-600 rounded-full flex items-center justify-center mx-auto mb-8 border border-green-100 shadow-inner">
                <svg class="h-12 w-12" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="3" d="M5 13l4 4L19 7" />
                </svg>
              </div>

              <template v-if="selectedOption === 'gala'">
                <h2 class="text-3xl font-black text-gray-900 mb-3 tracking-tight">Participation Secured!</h2>
                <p class="text-gray-500 mb-8 text-sm leading-relaxed">
                  Your seat at the Award Ceremony is confirmed. We've sent a detailed itinerary and invoice to your registered email.
                </p>
                <div class="space-y-4">
                   <button @click="downloadFile('view_award_invitation')" class="w-full py-5 bg-[#cc2b2b] text-white font-black rounded-2xl hover:bg-black transition shadow-xl flex items-center justify-center gap-3">
                     <span class="text-xl">📩</span>
                     <span class="uppercase tracking-widest text-xs">Download Invitation Card</span>
                   </button>
                   <button @click="downloadFile('view_recognition_certificate')" class="w-full py-5 bg-gray-50 text-gray-600 font-bold rounded-2xl hover:bg-gray-100 transition flex items-center justify-center gap-3 text-xs uppercase tracking-widest">
                     <span>📜</span>
                     <span>Recognition Certificate</span>
                   </button>
                </div>
              </template>

              <template v-else>
                <h2 class="text-3xl font-black text-gray-900 mb-3 tracking-tight">Recognition Verified</h2>
                <p class="text-gray-500 mb-8 text-sm leading-relaxed">
                  Your digital recognition status is now active. You can download and share your official certificate across professional networks.
                </p>
                <div class="space-y-4">
                   <button @click="downloadFile('view_recognition_certificate')" class="w-full py-5 bg-gray-900 text-white font-black rounded-2xl hover:bg-black transition shadow-xl flex items-center justify-center gap-3">
                     <span class="text-xl">📜</span>
                     <span class="uppercase tracking-widest text-xs">Download High-Res Certificate</span>
                   </button>
                   <p class="text-[10px] text-gray-400 mt-4 leading-relaxed">
                     Changed your mind? <br>
                     <button @click="step = 7; selectedOption = 'gala'" class="text-amber-600 font-bold underline">Upgrade to Ceremony Pass</button> to meet the Jury in person.
                   </p>
                </div>
              </template>
            </div>

            <div class="pt-10">
              <p class="text-xs text-gray-400 uppercase font-bold tracking-[0.3em] mb-4">Nashik Executive Gala 2025</p>
              <div class="flex justify-center gap-8 items-center text-gray-400">
                <div class="text-center">
                  <div class="text-lg font-bold">25</div>
                  <div class="text-[10px]">APRIL</div>
                </div>
                <div class="h-8 w-px bg-gray-200"></div>
                <div class="text-center">
                  <div class="text-lg font-bold">7:00</div>
                  <div class="text-[10px]">PM IST</div>
                </div>
              </div>
            </div>
          </div>
        </template>
        
        <!-- GLOBAL NAVIGATION FOOTER (Steps 2-5) -->
        <div v-if="step >= 2 && step <= 5 && !loadingState" class="mt-10 border-t border-gray-100 pt-6 flex items-center justify-between">
            <button @click="prevStep" class="flex items-center gap-2 text-xs font-black text-gray-400 hover:text-gray-900 uppercase tracking-widest transition-colors">
               <svg class="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7" /></svg>
               Back
            </button>

            <div class="flex items-center gap-6">
              <button v-if="step === 3" @click="nextStep(4, 'Early Review', 'Socials Skipped')" class="text-[10px] font-black text-gray-400 hover:text-[#cc2b2b] uppercase tracking-[0.2em] transition-colors">
                SKIP
              </button>
              <button v-if="step === 4" @click="nextStep(5, 'Strong Contender', 'Media Skipped')" class="text-[10px] font-black text-gray-400 hover:text-[#cc2b2b] uppercase tracking-[0.2em] transition-colors">
                SKIP
              </button>
              
              <button @click="handleGlobalNext" :disabled="step === 5 && !form.terms_agreed" :class="[step === 5 && !form.terms_agreed ? 'opacity-50 cursor-not-allowed' : '', 'px-8 py-3 bg-gray-900 text-white font-black rounded-xl hover:bg-black transition shadow-lg tracking-widest uppercase text-xs']">
                {{ step === 5 ? 'SUBMIT FOR JURY' : 'CONTINUE' }}
              </button>
            </div>
        </div>
      </div>
        
        <!-- Eligibility Celebration Overlay -->
        <Transition 
          enter-active-class="transition duration-500 ease-out" 
          enter-from-class="opacity-0 scale-95 translate-y-4" 
          enter-to-class="opacity-100 scale-100 translate-y-0"
          leave-active-class="transition duration-300 ease-in" 
          leave-from-class="opacity-100 scale-100" 
          leave-to-class="opacity-0 scale-95"
        >
          <div v-if="isCheckingEligibility" class="absolute inset-0 bg-white/95 backdrop-blur-xl z-[200] flex flex-col items-center justify-center p-8 text-center rounded-[2rem] overflow-hidden border border-green-100/50">
             <!-- Confetti Canvas bound to this div -->
             <canvas ref="confettiCanvas" class="absolute inset-0 w-full h-full z-0 pointer-events-none"></canvas>
             
             <div class="relative z-10 flex flex-col items-center">
               <div class="h-28 w-28 rounded-full bg-green-50 flex items-center justify-center mb-8 shadow-[0_0_50px_rgba(16,185,129,0.2)]">
                 <svg class="h-14 w-14 text-green-500" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7" /></svg>
               </div>
               
               <h2 class="text-3xl sm:text-4xl font-black text-gray-900 mb-4 tracking-tight">
                 Eligibility Confirmed! 🎉
               </h2>
               
               <p class="text-gray-600 max-w-md mb-10 text-[15px] sm:text-base leading-relaxed">
                 Based on your business growth and market presence, you are a <strong class="text-gray-900 border-b-2 border-green-400">strong candidate</strong> for the <strong class="text-gray-900">{{ form.award_category || 'selected category' }}</strong> award. Your profile looks incredibly promising!
               </p>

               <button @click="proceedToStep4" class="px-10 py-4 bg-gray-900 text-white font-black rounded-xl hover:bg-black transition shadow-2xl hover:shadow-[0_10px_40px_rgba(0,0,0,0.3)] hover:-translate-y-1 tracking-widest uppercase text-xs w-full sm:w-auto">
                 Complete Visual Profile →
               </button>
             </div>
          </div>
        </Transition>
    </div>



    <!-- Unified Dynamic WhatsApp Manager Assistant -->
    <Transition name="slide-up">
      <div v-if="showFloatingManager && !isManagerMinimized" class="fixed bottom-6 right-6 z-[100] w-[320px] max-w-[calc(100vw-3rem)] animate-bounce-subtle">
         <div class="bg-white rounded-3xl shadow-[0_30px_70px_rgba(0,0,0,0.2)] border border-gray-100 overflow-hidden flex flex-col transition-all">
            <!-- WhatsApp Header -->
            <div class="bg-[#075e54] p-4 flex items-center gap-3">
               <div class="relative">
                  <img :src="managerDetails.image || '/assets/crm/images/manager_fallback.jpg'" class="h-10 w-10 rounded-full object-cover border-2 border-white/20 shadow-sm" />
                  <span class="absolute bottom-0.5 right-0.5 h-3 w-3 bg-green-500 border-2 border-[#075e54] rounded-full"></span>
               </div>
               <div class="flex-1">
                  <p class="text-white text-[13px] font-black leading-none mb-1">{{ managerDetails.name }}</p>
                  <div class="flex items-center gap-1.5">
                    <span class="h-1.5 w-1.5 bg-green-400 rounded-full animate-pulse"></span>
                    <p class="text-white/70 text-[10px] font-bold uppercase tracking-wider">Online Now</p>
                  </div>
               </div>
               <button @click="isManagerMinimized = true" class="text-white/40 hover:text-white transition">
                  <svg class="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7" /></svg>
               </button>
            </div>

            <!-- WhatsApp Message Body -->
            <div class="p-4 bg-[#e5ddd5] relative">
               <div class="absolute inset-0 opacity-[0.07] pointer-events-none" style="background-image: url('https://user-images.githubusercontent.com/15075759/28719144-86dc0f70-73b1-11e7-911d-60d70fcded21.png'); background-repeat: repeat; background-size: 200px;"></div>
               
               <div class="relative z-10">
                  <div class="bg-white rounded-xl p-3 shadow-md max-w-[90%] relative rounded-tl-none ml-2">
                     <!-- Bubble Tail -->
                     <div class="absolute -left-2 top-0 text-white">
                        <svg width="12" height="12" viewBox="0 0 12 12" fill="none" xmlns="http://www.w3.org/2000/svg"><path d="M12 0L0 0L12 12L12 0Z" fill="white"/></svg>
                     </div>
                     
                     <div v-if="managerTyping" class="flex gap-1 py-1">
                        <span class="h-1.5 w-1.5 bg-gray-300 rounded-full animate-bounce"></span>
                        <span class="h-1.5 w-1.5 bg-gray-300 rounded-full animate-bounce [animation-delay:0.2s]"></span>
                        <span class="h-1.5 w-1.5 bg-gray-300 rounded-full animate-bounce [animation-delay:0.4s]"></span>
                     </div>
                     <p v-else class="text-[12px] text-gray-800 leading-relaxed font-semibold">
                        {{ managerMessage }}
                     </p>
                     <p class="text-[9px] text-gray-400 text-right mt-1 font-bold">
                        {{ new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }) }}
                     </p>
                  </div>
               </div>
            </div>

            <!-- WhatsApp Footer / Contact Card -->
            <div class="bg-white px-5 py-4 border-t border-gray-100 italic">
               <div class="flex items-center gap-3 mb-4 bg-gray-50/50 p-2 rounded-xl border border-gray-100">
                  <div class="h-10 w-10 bg-[#25d366]/10 rounded-full flex items-center justify-center">
                     <svg class="h-6 w-6 text-[#25d366]" fill="currentColor" viewBox="0 0 24 24"><path d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.414 0 .018 5.396.015 12.03c0 2.12.554 4.189 1.602 6.06L0 24l6.12-1.605a11.751 11.751 0 005.923 1.577h.005c6.632 0 12.032-5.396 12.035-12.03a11.751 11.751 0 00-3.613-8.527z"/></svg>
                  </div>
                  <div>
                    <p class="text-[9px] font-black text-gray-400 uppercase tracking-[0.2em] mb-0.5">Contact Support</p>
                    <p class="text-[13px] font-black text-gray-900 tracking-tight">+{{ managerDetails.phone }}</p>
                  </div>
               </div>
               <a :href="`https://wa.me/${managerDetails.phone}?text=Hi ${managerDetails.name}, I'm ${form.first_name || ''} ${form.last_name || ''} (${form.brand_name || form.organization || 'Individual'}) filling the nomination (ID: ${sessionLead}). Need some help.`" target="_blank" class="block w-full py-4 bg-[#25d366] text-white text-center rounded-2xl font-black text-[13px] shadow-lg hover:shadow-xl transition-all active:scale-95 uppercase tracking-widest">
                  Start Chat on WhatsApp
               </a>
            </div>
         </div>
      </div>
    </Transition>

    <!-- Minimized Floating Manager Bubble -->
    <Transition name="fade">
      <button 
        v-if="isManagerMinimized" 
        @click="isManagerMinimized = false" 
        class="fixed bottom-6 right-6 z-[100] h-14 w-14 bg-[#25d366] rounded-full shadow-2xl flex items-center justify-center border-4 border-white animate-bounce-subtle group hover:scale-110 transition-all"
      >
        <div class="relative">
           <img :src="managerDetails.image || '/assets/crm/images/manager_fallback.jpg'" class="h-10 w-10 rounded-full object-cover" />
           <span class="absolute -top-1 -right-1 h-4 w-4 bg-red-500 border-2 border-white rounded-full flex items-center justify-center">
              <span class="h-1.5 w-1.5 bg-white rounded-full animate-ping"></span>
           </span>
           <!-- Tooltip -->
           <div class="absolute right-16 top-1/2 -translate-y-1/2 bg-gray-900 text-white text-[10px] font-black px-3 py-1.5 rounded-lg whitespace-nowrap opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none">
              Chat with {{ managerDetails.name }}
           </div>
        </div>
      </button>
    </Transition>
  </div>
</template>

<style scoped>
.animate-fade-in { animation: fadeIn 0.4s ease-out; }
@keyframes fadeIn {
  from { opacity: 0; transform: translateY(5px); }
}
.animate-bounce-subtle {
  animation: bounce-subtle 3s infinite;
}
@keyframes bounce-subtle {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-5px); }
}

.slide-up-enter-active {
  transition: all 0.5s cubic-bezier(0.175, 0.885, 0.32, 1.275);
}
.slide-up-enter-from {
  opacity: 0;
  transform: translateY(100px);
}
</style>

<script setup>
import { ref, onMounted, computed, nextTick, watch } from 'vue'
import confetti from 'canvas-confetti'

const step = ref(1)
const showIndustryMenu = ref(false)
const loadingState = ref(false)
const loadingMsg = ref("")
const eventDetails = ref(null)
const extraPasses = ref(0)
const sessionToken = ref(null)
const sessionLead = ref(null)

const isCheckingEligibility = ref(false)
const hasSeenEligibility = ref(false)
const confettiCanvas = ref(null)

const indianStates = [
  "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chhattisgarh", "Goa", "Gujarat", "Haryana", 
  "Himachal Pradesh", "Jharkhand", "Karnataka", "Kerala", "Madhya Pradesh", "Maharashtra", "Manipur", 
  "Meghalaya", "Mizoram", "Nagaland", "Odisha", "Punjab", "Rajasthan", "Sikkim", "Tamil Nadu", 
  "Telangana", "Tripura", "Uttar Pradesh", "Uttarakhand", "West Bengal", "Andaman and Nicobar Islands", 
  "Chandigarh", "Dadra and Nagar Haveli and Daman and Diu", "Delhi", "Jammu and Kashmir", "Ladakh", 
  "Lakshadweep", "Puducherry"
]

const managerDetails = ref({
  name: 'Aman G ',
  image: '/files/dailygram_aman_gupta_portrait.jpg',
  phone: '919923948333'
})
const showFloatingManager = ref(false)
const isManagerMinimized = ref(false)
const managerTyping = ref(false)
const managerMessage = ref('')
let inactivityTimer = null

const startInactivityCheck = () => {
  if (inactivityTimer) clearTimeout(inactivityTimer)
  if (step.value >= 6) return
  
  inactivityTimer = setTimeout(() => {
    if (!showFloatingManager.value && !isManagerMinimized.value) {
      managerMessage.value = `${form.value.first_name || 'Hi'} Ji, seems you are facing difficulties in filling the form. If you need help, I am online.`
      showFloatingManager.value = true
      managerTyping.value = true
      setTimeout(() => managerTyping.value = false, 2000)
    }
  }, 45000)
}

const queuePosition = ref(Math.floor(Math.random() * 15) + 8)
const remainingSlots = ref(Math.floor(Math.random() * 4) + 2)

const tickerItems = [
  { name: 'S. Kulkarni', city: 'Pune' },
  { name: 'R. Shah', city: 'Nashik' },
  { name: 'N. Deshmukh', city: 'Mumbai' },
  { name: 'A. Patel', city: 'Aurangabad' }
]
const tickerIndex = ref(0)
const tickerItem = computed(() => tickerItems[tickerIndex.value])

onMounted(() => {
  setInterval(() => {
    tickerIndex.value = (tickerIndex.value + 1) % tickerItems.length
  }, 4000)
})

const shortlistAck = ref(false)
const selectedOption = ref('gala')
const headshotPayload = ref(null)
const headshotFilename = ref("")
const photoUploaded = ref(false)

const form = ref({
  salutation: 'Mr',
  first_name: '',
  last_name: '',
  client_name: '', // Full name will be computed for legacy/API
  email: '',
  mobile_number: '',
  brand_name: '',
  legal_name: '',
  award_category: '',
  company_name: '', // Maps to Legal Name in backend
  organization: '', // Maps to Brand Name in backend
  state: 'Maharashtra', // Maps to Territory
  district: '',
  event: '',
  identity_leader_in: '',
  identity_work_in: '',
  has_gst: 0,
  gst_number: '',
  company_type: '',
  company_website: '',
  no_of_employees: '',
  incrporation_date: '',
  instagram_brand: '',
  instagram_awardee: '',
  nominee_photo: '',
  nominee_brand_logo: '',
  certificate_name: '',
  terms_agreed: false
})

const winProbability = computed(() => {
  const mapping = { 1: 15, 2: 32, 3: 48, 4: 65, 5: 82, 6: 94 }
  return mapping[step.value] || 95
})

// Statement Editing (Phase 5)
const statementFocused = ref(false)
const statementEditRef = ref(null)

const onStatementEdit = (e) => {
  form.value.identity_leader_in = e.target.innerText.trim()
}

// Conversion Triggers & Timers
const stepStartTime = ref(Date.now())
const showWhatsAppPopup = ref(false)
const whatsappTimer = ref(null)

const downloadFile = (apiMethod) => {
  const method = apiMethod.includes('certificate') ? 'view_recognition_certificate' : 'view_award_invitation'
  const url = `/api/method/crm.api.certification.${method}?token=${sessionToken.value || ''}&lead_id=${sessionLead.value || ''}`
  window.open(url, '_blank')
}

const startStepTimer = () => {
  stepStartTime.value = Date.now()
  if (whatsappTimer.value) clearTimeout(whatsappTimer.value)
  showWhatsAppPopup.value = false
  
  // 180 seconds = 3 minutes
  whatsappTimer.value = setTimeout(() => {
    showWhatsAppPopup.value = true
  }, 180000)
}

// Media Upload Logic
const mediaPayload = ref({ data: null, filename: '', fieldname: '' })
const uploadsCompleted = ref({ nominee_photo: false, nominee_brand_logo: false })

// Debounce timer for autosaves
let saveTimeout = null

onMounted(async () => {
  // Load razorpay JS silently
  if (!document.getElementById('razorpay-js')) {
    const script = document.createElement('script');
    script.id = 'razorpay-js';
    script.src = 'https://checkout.razorpay.com/v1/checkout.js';
    script.async = true;
    document.body.appendChild(script);
  }

  const urlParams = new URLSearchParams(window.location.search)
  const eventId = urlParams.get('event')
  const paramLeadId = urlParams.get('x')
  const token = urlParams.get('token')

  if(paramLeadId) {
    sessionLead.value = paramLeadId
    if(window.history.replaceState) {
        const urlArgs = new URL(window.location)
        urlArgs.searchParams.delete('token')
        urlArgs.searchParams.delete('lead')
        window.history.replaceState({}, '', urlArgs)
    }
    await restoreSessionState(null, paramLeadId)
  } else if(token) {
    sessionToken.value = token
    if(window.history.replaceState && urlParams.get('x')) {
        const urlArgs = new URL(window.location)
        urlArgs.searchParams.delete('x')
        window.history.replaceState({}, '', urlArgs)
    }
    await restoreSessionState(token, null)
  } else if (eventId) {
    form.value.event = eventId
    await loadEventDetails(eventId)
  }
  
  if (step.value > 0) startStepTimer()
})

const loadEventDetails = async (eventId) => {
  try {
    const res = await fetch(`/api/method/crm.api.public_nomination.get_event_details?event_id=${eventId}`)
    const payload = await res.json()
    if(payload.message && payload.message.status === 'success') {
      eventDetails.value = payload.message
    }
  } catch(e) { console.error(e) }
}

const restoreSessionState = async (token, lead_id) => {
  loadingState.value = true
  loadingMsg.value = "Securely authenticating session..."
  try {
    let q = []
    if (token) q.push(`token=${token}`)
    if (lead_id) q.push(`lead_id=${lead_id}`)
    const res = await fetch(`/api/method/crm.api.public_nomination.get_lead_state?${q.join('&')}`)
    const payload = await res.json()
    if(payload.message && payload.message.status === 'success') {
      const data = payload.message
      
      // CRITICAL: Re-bind session trackers so future autosaves/checkouts work!
      sessionToken.value = data.guest_token
      sessionLead.value = data.lead_id

      form.value.salutation = data.salutation || 'Mr'
      form.value.first_name = data.first_name
      form.value.last_name = data.last_name
      form.value.client_name = data.client_name
      form.value.email = data.email
      form.value.award_category = data.award_category
      form.value.mobile_number = data.mobile_number
      form.value.district = data.district
      form.value.state = data.state || data.territory
      form.value.brand_name = data.brand_name || data.organization
      form.value.legal_name = data.legal_name || data.company_name
      form.value.identity_leader_in = data.identity_leader_in
      form.value.identity_work_in = data.identity_work_in
      form.value.has_gst = data.has_gst
      form.value.gst_number = data.gst_number
      form.value.company_type = data.company_type
      form.value.company_website = data.company_website
      form.value.no_of_employees = data.no_of_employees
      form.value.incrporation_date = data.incrporation_date
      form.value.instagram_brand = data.instagram_brand
      form.value.instagram_awardee = data.instagram_awardee
      form.value.company_name = data.company_name
      form.value.nominee_photo = data.nominee_photo
      form.value.nominee_brand_logo = data.nominee_brand_logo
      form.value.certificate_name = data.certificate_name || data.client_name
      
      if (payload.message.manager_details) {
        managerDetails.value = payload.message.manager_details
      }
      
      form.value.event = data.event
      eventDetails.value = data.event_details
      
      // Map CRM Status to 7-Step UI model
      if (data.lead_status === 'Started') step.value = 2
      else if (data.lead_status === 'Early Review') step.value = 3
      else if (data.lead_status === 'Strong Contender') step.value = 4
      else if (data.lead_status === 'Jury Ready') step.value = 5
      else if (data.lead_status === 'Under Review') step.value = 6
      else if (data.lead_status === 'Shortlisted') step.value = 7
      else if (data.lead_status === 'Confirmed') step.value = 8
      else step.value = 1

      if (data.nominee_photo) uploadsCompleted.value.nominee_photo = true
      if (data.nominee_brand_logo) uploadsCompleted.value.nominee_brand_logo = true

      startStepTimer()
    }
  } catch(e) { console.error(e) }
  loadingState.value = false
}

const generateSoftLead = async () => {
  loadingState.value = true
  loadingMsg.value = "Creating Secure Profile..."
  try {
    // Consolidate for backend compatibility
    form.value.client_name = `${form.value.salutation || ''} ${form.value.first_name || ''} ${form.value.last_name || ''}`.trim()
    
    const res = await fetch('/api/method/crm.api.public_nomination.initialize_soft_lead', {
      method: "POST",
      headers: { "Content-Type": "application/json", "Accept": "application/json", "X-Frappe-CSRF-Token": typeof window !== 'undefined' ? window.csrf_token || '' : '' },
      body: JSON.stringify({ data: form.value, token: sessionToken.value, lead_id: sessionLead.value })
    })
    const payload = await res.json()
    if (payload.message && payload.message.status === 'success') {
      sessionToken.value = payload.message.guest_token
      sessionLead.value = payload.message.lead_id
      if (payload.message.manager_details) {
        managerDetails.value = payload.message.manager_details
      }
      
      // Update Address Bar seamlessly to inject secure Token tracking parameters natively
      if(window.history.pushState) {
        const urlArgs = new URL(window.location)
        urlArgs.searchParams.delete('x')
        urlArgs.searchParams.delete('lead')
        urlArgs.searchParams.set('token', payload.message.guest_token)
        window.history.pushState({}, '', urlArgs)
      }
      
      
      step.value = 2
      startStepTimer()
    } else {
      alert("Failed to create profile securely.")
    }
  } catch(e) { console.error(e) }
  loadingState.value = false
}

const nextStep = async (targetStep, status, dropOff) => {
  step.value = targetStep
  startStepTimer()
  await triggerAutosave(dropOff, status, (targetStep - 1) * 15)
}

const handleGlobalNext = () => {
  if (step.value === 2) nextStep(3, 'Early Review', 'Business Identity Filled')
  else if (step.value === 3) {
    if (hasSeenEligibility.value) {
      nextStep(4, 'Early Review', 'Socials Filled')
      return
    }
    
    isCheckingEligibility.value = true
    hasSeenEligibility.value = true
    
    nextTick(() => {
      if (confettiCanvas.value) {
        const myConfetti = confetti.create(confettiCanvas.value, { resize: true, useWorker: true })
        myConfetti({
          particleCount: 150,
          spread: 100,
          origin: { y: 0.6 },
          colors: ['#f59e0b', '#10b981', '#ef4444', '#3b82f6']
        })
      }
    })
  }
  else if (step.value === 4) {
    // Pre-fill identity_leader_in from award_category when entering Step 5
    if (!form.value.identity_leader_in && form.value.award_category) {
      form.value.identity_leader_in = form.value.award_category
    }
    nextStep(5, 'Strong Contender', 'Media Uploaded')
  }
  else if (step.value === 5) commitForJury()
  else if (step.value === 6) {
    // Already in Step 6 - maybe they clicked 'Continue' again
    handleGlobalNextSimulated()
  }
  else if (step.value === 7) {
    if (selectedOption.value === 'digital') {
       // Support-only/Free path
       loadingState.value = true
       loadingMsg.value = "Generating Digital Recognition..."
       setTimeout(() => {
          loadingState.value = false
          nextStep(8, 'Shortlisted', 'Digital Certificate Issued')
       }, 1500)
    } else {
       // Premium Participation path
       processPayment()
    }
  }
}

const proceedToStep4 = () => {
  isCheckingEligibility.value = false
  nextStep(4, 'Early Review', 'Socials Filled')
}

const jumpToStep = (target) => {
  if (target < step.value) {
    step.value = target
    startStepTimer()
  }
}

const prevStep = () => {
  if (step.value > 1) {
    step.value--
    startStepTimer()
  }
}

const triggerAutosave = (drop_off_point, status, completion) => {
  if (saveTimeout) clearTimeout(saveTimeout)
  saveTimeout = setTimeout(async () => {
     if(!sessionToken.value) return;
     try {
       await fetch('/api/method/crm.api.public_nomination.autosave_nomination', {
          method: "POST",
          headers: { "Content-Type": "application/json", "Accept": "application/json", "X-Frappe-CSRF-Token": typeof window !== 'undefined' ? window.csrf_token || '' : '' },
          body: JSON.stringify({
             token: sessionToken.value, 
             lead_id: sessionLead.value,
             data: {
               ...form.value,
               drop_off_step: drop_off_point,
               profile_completion_percent: completion || form.value.profile_completion_percent,
               status: status || 'Early Review'
             }
          })
       })
     } catch(e) { console.error(e) }
  }, 1000)
}

const commitForJury = async () => {
  loadingState.value = true
  loadingMsg.value = "Locking Profile & Submitting to Jury..."
  try {
    await fetch('/api/method/crm.api.public_nomination.autosave_nomination', {
        method: "POST",
        headers: { "Content-Type": "application/json", "Accept": "application/json", "X-Frappe-CSRF-Token": typeof window !== 'undefined' ? window.csrf_token || '' : '' },
        body: JSON.stringify({
            token: sessionToken.value, 
            lead_id: sessionLead.value,
            data: {
              status: 'Under Review',
              drop_off_step: 'Awaiting Jury Decision',
              profile_completion_percent: 90
            }
        })
    })
    step.value = 6
    startStepTimer()
  } catch(e) { console.error(e) }
  loadingState.value = false
}

const handleGlobalNextSimulated = () => {
    // Simulate Jury Decision for the demo/flow
    loadingState.value = true
    loadingMsg.value = "Finalizing Jury Score..."
    setTimeout(() => {
       loadingState.value = false
       nextStep(7, 'Shortlisted', 'Jury Approved')
    }, 2000)
}

watch(() => step.value, (newStep) => {
  startInactivityCheck()
  if (newStep === 6) {
    // Delayed Manager Reach-out for Step 6 (Contextual)
    setTimeout(() => {
      managerMessage.value = `You seems winner already 😉, ${form.value.first_name} Ji! I am your nomination manager, and shall get your application shortlisted on priority ⚡️`
      showFloatingManager.value = true
      managerTyping.value = true
      
      // Play a subtle ping sound
      try {
        const audio = new Audio('https://assets.mixkit.co/active_storage/sfx/2869/2869-preview.mp3');
        audio.volume = 0.4;
        audio.play().catch(e => console.log("Audio play blocked by browser policy"));
      } catch(e) {}

      setTimeout(() => {
        managerTyping.value = false
      }, 2500)
    }, 4000)
  } else {
    showFloatingManager.value = false
  }
})

onMounted(() => {
  startInactivityCheck()
})

const processPayment = async () => {
  if(!shortlistAck.value) return;
  loadingState.value = true
  loadingMsg.value = "Connecting to Secure Gateway..."

  try {
    await triggerAutosave('Gateway Redirected', 'Payment Pending', 95)
    
    let q = []
    if(sessionToken.value) q.push(`token=${sessionToken.value}`)
    if(sessionLead.value) q.push(`lead_id=${sessionLead.value}`)
    const res = await fetch(`/api/method/crm.api.public_nomination.create_nomination_order?${q.join('&')}&extra_passes=${extraPasses.value}`, {
      method: "POST",
      headers: { "Content-Type": "application/json", "Accept": "application/json", "X-Frappe-CSRF-Token": typeof window !== 'undefined' ? window.csrf_token || '' : '' },
    })
    const payload = await res.json()
    
    if(!payload.message || payload.message.status !== 'success') {
      alert("Failed to compute order block. " + (payload.message ? payload.message.message : ''))
      loadingState.value = false; return;
    }

    const { order_id, transaction_id, key_id, amount, lead_id } = payload.message

    const options = {
      key: key_id,
      amount: amount,
      currency: "INR",
      name: "Dailygram CRM Event",
      description: `Nomination Setup`,
      image: "/assets/crm/images/logo.svg",
      order_id: order_id,
      theme: { color: "#cc2b2b" },
      prefill: {
        name: form.value.client_name,
        email: form.value.email,
        contact: form.value.mobile_number
      },
      handler: async function (response) {
        await verifyPayment(response, transaction_id, lead_id)
      },
      modal: {
        ondismiss: function() { loadingState.value = false }
      }
    };
    const rzp = new window.Razorpay(options);
    rzp.on('payment.failed', function (resp){ loadingState.value = false; alert("Payment Failed"); });
    rzp.open();
  } catch(e) {
    loadingState.value = false
    console.error(e)
  }
}

const verifyPayment = async (rawRazorpayMeta, transaction_id, lead_id) => {
  loadingState.value = true
  loadingMsg.value = "Verifying Ledger Signatures..."
  try {
    const res = await fetch('/api/method/crm.api.public_nomination.verify_nomination_payment', {
      method: "POST",
      headers: { "Content-Type": "application/json", "Accept": "application/json", "X-Frappe-CSRF-Token": typeof window !== 'undefined' ? window.csrf_token || '' : '' },
      body: JSON.stringify({ 
        razorpay_payment_id: rawRazorpayMeta.razorpay_payment_id,
        razorpay_order_id: rawRazorpayMeta.razorpay_order_id,
        razorpay_signature: rawRazorpayMeta.razorpay_signature,
        transaction_id: transaction_id,
        lead_id: lead_id
      })
    })

    const verifyMeta = await res.json()
    if(verifyMeta.message && verifyMeta.message.status === 'success') {
      step.value = 8 // Post Payment
    } else { alert("Payment verification rejected."); }
  } catch(e) { console.error(e); }
  loadingState.value = false
}

const handleFileUpload = (e, fieldname) => {
  const file = e.target.files[0]
  if(!file) return
  mediaPayload.value = { data: null, filename: file.name, fieldname: fieldname }
  const reader = new FileReader()
  reader.onload = (ev) => { 
    mediaPayload.value.data = ev.target.result 
    uploadFileAction(fieldname)
  }
  reader.readAsDataURL(file)
}

const uploadFileAction = async (fieldname) => {
  loadingState.value = true
  loadingMsg.value = `Uploading ${fieldname === 'nominee_photo' ? 'Headshot' : 'Brand Logo'}...`
  try {
    const res = await fetch('/api/method/crm.api.public_nomination.upload_file', {
        method: "POST",
        headers: { "Content-Type": "application/json", "Accept": "application/json", "X-Frappe-CSRF-Token": typeof window !== 'undefined' ? window.csrf_token || '' : '' },
        body: JSON.stringify({ 
          token: sessionToken.value, 
          lead_id: sessionLead.value, 
          file_data: mediaPayload.value.data, 
          filename: mediaPayload.value.filename,
          fieldname: fieldname
        })
    })
    const payload = await res.json()
    if(payload.message && payload.message.status === 'success') {
      uploadsCompleted.value[fieldname] = true
      form.value[fieldname] = payload.message.file_url
      triggerAutosave('Media Uploaded', 'Strong Contender')
    }
  } catch(e) { console.error(e) }
  loadingState.value = false
}
</script>

<style scoped>
.animate-fade-in { animation: fadeIn 0.4s ease-out; }
@keyframes fadeIn {
  from { opacity: 0; transform: translateY(5px); }
  to { opacity: 1; transform: translateY(0); }
}
.slide-up-enter-active, .slide-up-leave-active { transition: all 0.5s ease; }
.slide-up-enter-from { opacity: 0; transform: translateY(100px); }
.slide-up-leave-to { opacity: 0; transform: translateY(100px); }

@keyframes bounceSubtle {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-5px); }
}
.animate-bounce-subtle { animation: bounceSubtle 3s infinite ease-in-out; }
.brightness-0 { filter: brightness(0) invert(1); }
</style>
