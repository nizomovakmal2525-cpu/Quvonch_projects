-- Local Studio plugin. Only the preview folder created in this session is removed.
local toolbar = plugin:CreateToolbar("Quvonch Studio")
local button = toolbar:CreateButton("Gravity", "Play or close the six-world lab", "", "Gravity Lab")
local frames = game:GetService("RunService")
local shots = game:GetService("HttpService"):JSONDecode([==[__SHOTS__]==])
local names = {"EARTH","MARS","MOON","JUPITER","TITAN","ASTEROID"}
local palette = {"2191eb","ee7847","b8c5dc","e7a773","f19433","42618d"}
local folder,connection,oldCamera,oldType,cam
local function stop()
    if connection then connection:Disconnect() connection = nil end
    if folder then folder:Destroy() folder = nil end
    if cam and cam.Parent then cam.CFrame = oldCamera cam.CameraType = oldType end
    cam = nil
    button:SetActive(false)
end
plugin.Unloading:Connect(stop)
button.Click:Connect(function()
    if folder then stop() return end
    if frames:IsRunning() then return end
    folder = Instance.new("Folder")
    folder.Name = "Quvonch Gravity Preview"
    folder.Archivable = false
    folder.Parent = workspace
    cam = workspace.CurrentCamera
    oldType,oldCamera = cam.CameraType,cam.CFrame
    cam.CameraType = Enum.CameraType.Scriptable
    local origin = Vector3.new(0,1200,0)
    local function part(color,x,y,z,shape)
        local p = Instance.new("Part")
        p.Anchored,p.CanCollide,p.CanQuery,p.CanTouch = true,false,false,false
        p.Color = Color3.fromHex(color)
        p.Size = Vector3.new(x,y,z)
        p.Shape = shape or Enum.PartType.Block
        p.Material = Enum.Material.SmoothPlastic
        p.Parent = folder
        return p
    end
    local disk = part("284367",.25,8,8,Enum.PartType.Cylinder)
    disk.CFrame = CFrame.new(origin-Vector3.new(0,.125,0))*CFrame.Angles(0,0,math.pi/2)
    local world = part("ffffff",12,12,12,Enum.PartType.Ball)
    world.Position = origin+Vector3.new(3,6,-12)
    local bot = Instance.new("Model",folder)
    local function limb(color,x,y,z,w,h,d)
        local p = part(color,w,h,d)
        p.Parent = bot
        p.CFrame = CFrame.new(origin+Vector3.new(x,y,z))
        return p
    end
    local torso = limb("e6f4ff",0,.77,0,.68,.68,.5)
    bot.PrimaryPart = torso
    limb("f8feff",0,1.52,0,1,.85,.8)
    limb("14213d",0,1.5,.4,.91,.56,.16)
    local arms = {}
    for _,sign in ipairs({-1,1}) do
        limb("21f7fb",sign*.18,1.52,.5,.09,.19,.03).Material=Enum.Material.Neon
        limb("f47724",sign*.19,.22,0,.3,.44,.45)
        arms[sign]=limb("ff9c45",sign*.45,.8,0,.2,.62,.26)
    end
    local caption = Instance.new("BillboardGui",torso)
    caption.Size = UDim2.fromOffset(210,42)
    caption.StudsOffset = Vector3.new(0,1.64,0)
    local text = Instance.new("TextLabel",caption)
    text.Size = UDim2.fromScale(1,1)
    text.Font = Enum.Font.GothamBold
    text.BackgroundTransparency = 1
    text.TextColor3 = Color3.new(1,1,1)
    text.TextStrokeTransparency = 0
    text.TextSize = 20
    button:SetActive(true)
    local start=os.clock()
    connection=frames.Heartbeat:Connect(function()
        local now=(os.clock()-start)*24
        if now>=720 then stop() return end
        for i,q in ipairs(shots) do
            if now>=q.start and now<q["end"] then
                local dt=math.max(0,(now-q.start)/24-q.launch)
                local h=math.max(0,3*dt-q.g*dt*dt/2)
                local focus=origin+Vector3.new(0,.77+h,0)
                bot:PivotTo(CFrame.new(focus))
                for sign,arm in pairs(arms) do
                    arm.CFrame=torso.CFrame*CFrame.new(sign*.48,.21,0)*CFrame.Angles(0,0,sign*(.2+math.min(1,h)*2))*CFrame.new(0,-.29,0)
                end
                world.Color=Color3.fromHex(palette[i])
                text.Text=names[i]
                local a=q.orbit*((now-q.start)/(q["end"]-q.start)-.5)
                cam.CFrame=CFrame.lookAt(focus+Vector3.new(6*math.sin(a),q.lift,6*math.cos(a)),focus)
                break
            end
        end
    end)
end)
