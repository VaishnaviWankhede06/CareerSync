import React from "react";
import { Popover, PopoverContent, PopoverTrigger } from "../ui/popover";
import { Button } from "../ui/button";
import { Avatar, AvatarImage } from "../ui/avatar";
import { LogOut, User2 } from "lucide-react";
import { Link, useNavigate } from "react-router-dom";
import { useDispatch, useSelector } from "react-redux";
import axios from "axios";
import { USER_API_END_POINT } from "@/utils/constant";
import { setUser } from "@/redux/authSlice";
import { toast } from "sonner";


const Navbar = () => {
  const { user } = useSelector((store) => store.auth);
  const dispatch = useDispatch();
  const navigate = useNavigate();

  // const logoutHandler = async () => {
  //   try {
  //     const res = await axios.get(`${USER_API_END_POINT}/logout`, {
  //       withCredentials: true,
  //     });
  //     if (res.data.success) {
  //       dispatch(setUser(null));
  //       navigate("/");
  //       toast.success(res.data.message);
  //     }
  //   } catch (error) {
  //     console.error("Network Error:", error); // Log network errors
  //     if (error.response) {
  //       console.error("Error Response:", error.response); // Log the error response
  //       toast.error(error.response.data.message);
  //     } else {
  //       toast.error("Network error, please try again later.");
  //     }
  //   }
  // };


  const logoutHandler = async () => {
  try {
    const res = await axios.get(
      `${USER_API_END_POINT}/logout`,
      { withCredentials: true }
    );

    if (res.data.success) {
      dispatch(setUser(null));
      navigate("/");
      toast.success(res.data.message);
    }
  } catch (error) {
    console.error("Logout Error:", error);

    toast.error(
      error.response?.data?.message ||
      "Logout failed. Please try again."
    );
  }
};

  return (
    <div className="sticky shadow-md top-0 z-50 bg-white">
      <div className="flex items-center justify-between mx-auto max-w-7xl h-16">
        <div>
          <h1
            className="text-3xl  text-black font-bold"
            onClick={() => navigate("/")}
          >
            Career<span className="text-[#6A38C2]">Hive</span>
          </h1>
        </div>
        <div className="flex items-center gap-12">
          <ul className="flex font-medium items-center gap-5">
            {user && user.role === "recruiter" ? (
              <>
                <li>
                  <Link to="/admin/companies">Companies</Link>
                </li>
                <li>
                  <Link to="/admin/jobs">Jobs</Link>
                </li>
              </>
            ) : (
              <>
                <li className="text-black hover:text-purple-800">
                  <Link to="/">Home</Link>
                </li>
                <li className="text-black hover:text-purple-800">
                  <Link to="/jobs">Jobs</Link>
                </li>
                <li className="text-black hover:text-purple-800">
                  <Link to="/browse">Browse</Link>
                </li>
                {/* <li className="text-black hover:text-purple-800">
                  <Link to="/aboutus">About Us</Link>
                </li> */}
                 <li className="text-black hover:text-purple-800">
                  <Link to="/appliedjobs">Applied Jobs</Link>
                </li>
                <li className="text-black hover:text-purple-800">
                  <Link to="/notification">Notification</Link>
                </li>
                <li className="text-black hover:text-purple-800">
  <Link to="/ai-chat">AI Document Chat</Link>
</li>
              </>
            )}
          </ul>
          {!user ? (
            <div className="flex items-center gap-2">
              <Link to="/login">
                <Button className="bg-gray-800 text-white hover:bg-[#6A38C2] hover:text-white">
                  Login
                </Button>
              </Link>
              <Link to="/signup">
                <Button
                  className="bg-gray-800 text-white hover:bg-[#6A38C2] hover:text-white"
                  variant="outline"
                >
                  Sign Up
                </Button>
              </Link>
            </div>
          ) : (
            // <Popover>
            //   <PopoverTrigger asChild>
            //     <Avatar className="cursor-pointer">
            //       <AvatarImage
            //         src={user?.profile?.profilePhoto}
            //         alt="@shadcn"
            //       />
            //     </Avatar>
            //   </PopoverTrigger>
            //   <PopoverContent className="w-80">
            //     <div className="">
            //       <div className="flex gap-2 space-y-2">
            //         <Avatar className="cursor-pointer">
            //           <AvatarImage
            //             src={user?.profile?.profilePhoto}
            //             alt="@shadcn"
            //           />
            //         </Avatar>
            //         <div>
            //           <h4 className="font-medium">{user?.fullname}</h4>
            //           <p className="text-sm text-muted-foreground">
            //             {user?.profile?.bio}
            //           </p>
            //         </div>
            //       </div>
            //       <div className="flex flex-col my-2 text-gray-600">
            //         {user && user.role === "student" && (
            //           <div className="flex w-fit items-center gap-2 cursor-pointer">
            //             <User2 />
            //             <Button variant="link">
            //               {" "}
            //               <Link to="/profile">View Profile</Link>
            //             </Button>
            //           </div>
            //         )}

            //         <div className="flex w-fit items-center gap-2 cursor-pointer">
            //           <LogOut />
            //           <Button onClick={logoutHandler} variant="link">
            //             Logout
            //           </Button>
            //         </div>
            //       </div>
            //     </div>
            //   </PopoverContent>
            // </Popover>


            <Popover>
  {/* <PopoverTrigger asChild>
    <Avatar className="cursor-pointer">
      <AvatarImage
        src={user?.profile?.profilePhoto}
        alt={user?.fullname || "Profile"}
      />
    </Avatar>
  </PopoverTrigger> */}

  

  <PopoverTrigger asChild>
  <button
    type="button"
    className="flex-shrink-0 rounded-full border-2 border-purple-600"
  >
    <Avatar className="h-10 w-10 cursor-pointer">
      <AvatarImage
        src={user?.profile?.profilePhoto}
        alt={user?.fullname || "Profile"}
      />
      <User2 className="h-6 w-6" />
    </Avatar>
  </button>
</PopoverTrigger>

  <PopoverContent className="w-80">
    <div>
      {/* User Information */}
      <div className="flex items-center gap-3">
        <Avatar>
          <AvatarImage
            src={user?.profile?.profilePhoto}
            alt={user?.fullname || "Profile"}
          />
        </Avatar>

        <div className="min-w-0">
          <h4 className="font-medium">
            {user?.fullname}
          </h4>
          <p className="text-sm text-muted-foreground break-words">
            {user?.profile?.bio || user?.email}
          </p>
        </div>
      </div>

      {/* Student Profile Link */}
      {user?.role === "student" && (
        <div className="flex items-center gap-2 mt-3">
          <User2 className="h-5 w-5" />

          <Button variant="link" asChild>
            <Link to="/profile">
              View Profile
            </Link>
          </Button>
        </div>
      )}

      {/* Logout - Both Student and Recruiter */}
      <div className="flex items-center gap-2 mt-3 border-t pt-3">
        <LogOut className="h-5 w-5 text-red-600" />

        <Button
          variant="link"
          className="text-red-600"
          onClick={logoutHandler}
        >
          Logout
        </Button>
      </div>
    </div>
  </PopoverContent>
</Popover>

          )}
        </div>
      </div>
    </div>
  );
};

export default Navbar;
