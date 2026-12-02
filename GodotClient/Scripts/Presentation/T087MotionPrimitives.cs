using Godot;
using LegoSpaceRTS.SimCore;

namespace LegoSpaceRTS.Presentation;

/// <summary>Finite render-only response; no entity positions, rules or commands are written.</summary>
public sealed class T087MotionProfile
{
    public string Locomotion {get;set;}="";
    public string Forward {get;set;}="";
    public string Up {get;set;}="";
    public string Readiness {get;set;}="READY";
    public float Lift {get;set;}
    public float IdleAmplitude {get;set;}
    public float Frequency {get;set;}
    public float ImpulseDegrees {get;set;}
    public float TurnDegrees {get;set;}
    public float BankDegrees {get;set;}
    public float WheelRadius {get;set;}
    public float Stride {get;set;}
    public float HopHeight {get;set;}
    public float HopTravel {get;set;}
    public float RecoilDegrees {get;set;}
    public float StepHeight {get;set;}
    public float WeightShift {get;set;}
    public T087LightProfile[] Lights {get;set;}=Array.Empty<T087LightProfile>();
}

/// <summary>Two finite foot contacts, driven by the already interpolated legal view.
/// Director-approved stylized joints for7302; no terrain solver or simulation writes.</summary>
public sealed class T087WalkerMotion
{
    public Vector3[] Feet {get;}=new Vector3[2];
    public Basis[] FootBases {get;}=new[]{Basis.Identity,Basis.Identity};
    public bool[] Planted {get;}=new[]{true,true};
    public int Swing {get;private set;}=-1;
    public float Progress {get;private set;}
    public float Weight {get;private set;}
    public float YawOffset {get;private set;}
    private bool _initialized;
    private Vector3 _previous,_from,_goal;
    private Quaternion _fromRotation,_goalRotation;
    private float _duration,_pause,_rootYaw,_presentedYaw;
    private int _next;
    private static float Ease(float t)
    {
        // C2 cosine acceleration ramps with a broad middle stroke. The former
        // quintic's narrow speed peak made the outer toe rush during turns.
        const float ramp=.35f,maximum=1/(1-ramp);
        if(t>1-ramp)return 1-Ease(1-t);
        if(t<ramp)return .5f*maximum*(t-ramp/Mathf.Pi*MathF.Sin(Mathf.Pi*t/ramp));
        return maximum*(t-ramp*.5f);
    }
    public void Update(Transform3D root,Vector3[] rest,float delta,T087MotionProfile profile,bool moving)
    {
        if(!_initialized)
        {
            for(int i=0;i<2;i++){Feet[i]=root*rest[i];FootBases[i]=root.Basis.Orthonormalized();}
            _previous=root.Origin;_initialized=true;
            _rootYaw=_presentedYaw=MathF.Atan2(root.Basis.Z.X,root.Basis.Z.Z);
        }
        if(delta<=0)return;
        Vector3 velocity=(root.Origin-_previous)/delta;velocity.Y=0;_previous=root.Origin;
        float yaw=MathF.Atan2(root.Basis.Z.X,root.Basis.Z.Z),rate=Mathf.AngleDifference(_rootYaw,yaw)/delta;_rootYaw=yaw;
        _presentedYaw+=Mathf.AngleDifference(_presentedYaw,yaw)*(1-MathF.Exp(-8*delta));
        YawOffset=Mathf.AngleDifference(yaw,_presentedYaw);
        float speed=velocity.Length();
        _pause=Math.Max(0,_pause-delta);
        if(Swing<0 && _pause==0)
        {
            Vector3 desired=root*rest[_next];
            float heading=FootBases[_next].GetRotationQuaternion().AngleTo(root.Basis.GetRotationQuaternion());
            if((moving && speed>.03f) || Feet[_next].DistanceTo(desired)>.06f || heading>.08f)
            {
                Swing=_next;_next=1-_next;Progress=0;Planted[Swing]=false;
                _duration=speed>.03f?Math.Clamp(profile.Stride*.5f/speed,.20f,.48f):.32f;
                // Fast legal turns use shorter placement steps and a bounded
                // extrapolation of the observed heading. Without this, each
                // landing lagged a full step behind the chassis and stretched
                // the outside leg across its whole width.
                if(Math.Abs(rate)>.3f)_duration=Math.Max(.23f,Math.Min(_duration,.30f/(1+Math.Abs(rate))));
                Basis landing=new Basis(Vector3.Up,Math.Clamp(rate*_duration,-.4f,.4f))*root.Basis;
                _from=Feet[Swing];_goal=root.Origin+landing*rest[Swing]+velocity*(_duration+profile.Stride*.25f/Math.Max(speed,.03f));
                _goal.Y=desired.Y;_fromRotation=FootBases[Swing].GetRotationQuaternion();
                _goalRotation=landing.Orthonormalized().GetRotationQuaternion();
            }
            else if(Feet[1-_next].DistanceTo(root*rest[1-_next])>.06f)_next=1-_next;
        }
        if(Swing>=0)
        {
            Progress=Math.Min(1,Progress+delta/_duration);
            // A stopped chassis completes its airborne step and then places the
            // other foot. Retarget smoothly, never snap both feet back to rest.
            if(!moving && Progress<.8f)_goal=_goal.Lerp(root*rest[Swing],1-MathF.Exp(-9*delta));
            float eased=Ease(Progress),arch=MathF.Pow(MathF.Sin(Mathf.Pi*Progress),2);
            Feet[Swing]=_from.Lerp(_goal,eased)+Vector3.Up*(profile.StepHeight*arch);
            FootBases[Swing]=new Basis(_fromRotation.Slerp(_goalRotation,eased))*new Basis(Vector3.Right,.10f*MathF.Sin(Mathf.Tau*Progress)*arch);
            float target=(Swing==0?1:-1)*MathF.Sin(Mathf.Pi*Progress);
            Weight+=(target-Weight)*(1-MathF.Exp(-14*delta));
            if(Progress>=1){Feet[Swing]=_goal;FootBases[Swing]=new Basis(_goalRotation);Planted[Swing]=true;Swing=-1;_pause=.025f;}
        }
        else Weight+=(0-Weight)*(1-MathF.Exp(-8*delta));
    }
}
public sealed class T087LightProfile
{
    public string Group {get;set;}="";
    public string Colour {get;set;}="";
    public string State {get;set;}="";
    public string Kind {get;set;}="lamp";
    public float Energy {get;set;}
    public float LocalRange {get;set;}
    public float[][] Positions {get;set;}=Array.Empty<float[]>();
    public string[] MaterialTokens {get;set;}=Array.Empty<string>();
}
public sealed class T087MotionResponse
{
    public float Time {get;private set;}
    public float Active {get;private set;}
    public float Impulse {get;private set;}
    public float Turn {get;private set;}
    private float _delayed,_yaw;
    private bool _initialized;
    public void Update(PresentationEntity entity,float delta)
    {
        if(delta<=0)return;
        Time+=delta;
        float target=entity.Movement==MovementState.Moving && !entity.IsDestroyed?1:0;
        Active+=(target-Active)*(1-MathF.Exp(-12*delta));
        _delayed+=(target-_delayed)*(1-MathF.Exp(-3*delta));
        Impulse=2*(Active-_delayed);
        float yaw=entity.Orientation.Raw*Mathf.Tau/65536f;
        float rate=_initialized?Mathf.AngleDifference(_yaw,yaw)/delta:0;
        Turn+=(Math.Clamp(rate,-3,3)-Turn)*(1-MathF.Exp(-5*delta));
        _yaw=yaw;_initialized=true;
    }
    public static float Slide(float travel,float stride,float offset)
    {
        float p=Mathf.PosMod(travel/stride+offset,1);
        return (p<.5f?4*p-1:3-4*p)*stride*.25f;
    }
    public static bool Supports(float travel,float stride,float offset)=>Mathf.PosMod(travel/stride+offset,1)<.5f;
    // Sliding skis retain constant fore/aft support speed in mid-stroke. Round
    // only the reversal regions; both skis may slide during that handover.
    public static float MechanicalSlide(float travel,float stride)
    {
        float triangle=Slide(travel,stride,0)/(stride*.25f);
        float magnitude=Math.Abs(triangle);
        if(magnitude>.8f)
        {float corner=magnitude-.8f;magnitude=.8f+corner-corner*corner/.4f;}
        return MathF.CopySign(magnitude,triangle)*stride*.25f;
    }
    public static bool MechanicalSupport(float travel,float stride,bool left)
    {
        float phase=Mathf.PosMod(travel/stride+(left?0:.5f),1);
        return phase>.05f && phase<.45f;
    }
    public static float CrankLift(float slide,float radius)=>radius-MathF.Sqrt(Math.Max(0,radius*radius-slide*slide));
}
